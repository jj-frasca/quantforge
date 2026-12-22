"""Build the ADR-474 month-end marks from the filings saved by fetch_filings.py.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/ADR-474/build_panel.py <dir>``

Reads the ADR-455 membership, the ADR-467 class links and aliases.json. Writes filings.json.gz (name and
SHA-256 of every document read), marks-*.csv.gz and coverage.json beside this file. Prices only: it
computes no return and reads no fundamental.
"""

import csv
import gzip
import hashlib
import io
import json
import pathlib
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from app.data.fund_mark_panel import (
    Alias,
    Observation,
    bound_observations,
    match_marks,
    months_between,
)
from app.data.fund_schedules import (
    Mark,
    implied_prices,
    normalise_issuer,
    parse_nport,
    parse_schedule,
)
from app.research.cross_sectional.adr454_classes import class_keys, load_class_links

HERE = pathlib.Path(__file__).resolve().parent
ADR454 = HERE.parent / "ADR-454"
FIRST, LAST = "2011-06", "2026-06"


def read_filing(path: pathlib.Path) -> tuple[str, str, list[Observation]]:
    family, reported = path.name.split("_")[:2]
    raw = path.read_bytes()
    rows = []
    if path.suffix == ".xml":
        report = parse_nport(raw)
        reported = report.period.isoformat()
        for h in report.holdings:
            issuer, letter = normalise_issuer(h.name)
            letter = normalise_issuer(h.title)[1] or letter
            rows.append(
                Observation(family, path.name, issuer, letter, h.isin, h.implied)
            )
    else:
        holdings = parse_schedule(raw.decode("utf-8", errors="replace"))
        for holding, implied in zip(holdings, implied_prices(holdings), strict=True):
            if implied is not None:
                issuer, letter = normalise_issuer(holding.name)
                rows.append(
                    Observation(family, path.name, issuer, letter, None, implied)
                )
    return reported[:7], hashlib.sha256(raw).hexdigest(), rows


def write_gz(path: pathlib.Path, text: str) -> None:
    path.write_bytes(gzip.compress(text.encode(), compresslevel=9, mtime=0))


def cohorts() -> list[tuple[int, str]]:
    """(June snapshot year, class key) for every class in every snapshot."""
    years = json.loads((ADR454 / "membership-2011-2026.json").read_text())["years"]
    membership = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in years.items()}
    keys = class_keys(membership, load_class_links(ADR454 / "class-links.json"))
    return sorted({(year, key) for (year, _), key in keys.by_row.items()})


def held_months(members: list[tuple[int, str]]) -> dict[str, list[str]]:
    """Month-ends from each June snapshot naming a class through the following June."""
    held: dict[str, set[str]] = defaultdict(set)
    for year, key in members:
        held[key] |= set(months_between(f"{year}-06", min(f"{year + 1}-06", LAST)))
    return {key: sorted(found) for key, found in held.items()}


def main(corpus: pathlib.Path) -> None:
    paths = sorted(corpus.iterdir())
    by_month: dict[str, list[Observation]] = defaultdict(list)
    digests = {}
    with ProcessPoolExecutor() as pool:
        for path, (month, digest, rows) in zip(
            paths, pool.map(read_filing, paths, chunksize=4), strict=True
        ):
            digests[path.name] = digest
            if FIRST <= month <= LAST:
                by_month[month] += rows
    months = months_between(FIRST, LAST)
    aliases = [
        Alias(**a) for a in json.loads((HERE / "aliases.json").read_text())["aliases"]
    ]
    marks, dropped = {}, 0
    for month in months:
        bound = bound_observations(by_month[month])
        dropped += len(by_month[month]) - len(bound)
        marks[month] = match_marks(bound, aliases, month)

    # Two files, because the commit hook refuses anything over 500 KB.
    tables = {"2011-2018": io.StringIO(), "2019-2026": io.StringIO()}
    writers = {k: csv.writer(t, lineterminator="\n") for k, t in tables.items()}
    for writer in writers.values():
        writer.writerow(["class_key", "month", "price", "band", "families"])
    status: Counter[str] = Counter()
    last_seen, last_admitted, holes, unseen = {}, {}, {}, []
    members = cohorts()
    classes = held_months(members)
    for key, held in sorted(classes.items()):
        found = [marks[m].get(key, Mark("missing")) for m in held]
        seen = [i for i, mark in enumerate(found) if mark.status != "missing"]
        if not seen:
            unseen.append(key)
        final = seen[-1] if seen else -1
        for i, (month, mark) in enumerate(zip(held, found, strict=True)):
            after_end = mark.status == "missing" and i > final
            status["after_last_mark" if after_end else mark.status] += 1
            if mark.price is not None and mark.band is not None:
                writers["2011-2018" if month < "2019" else "2019-2026"].writerow(
                    [
                        key,
                        month,
                        f"{mark.price:.4f}",
                        f"{mark.band:.4f}",
                        "+".join(mark.families),
                    ]
                )
        if seen and final < len(held) - 1:
            last_seen[key] = held[final]
        admitted = [m for m, mark in zip(held, found, strict=True) if mark.price]
        if admitted and admitted[-1] != held[-1]:
            last_admitted[key] = admitted[-1]
        gaps = [
            m
            for m, mark in zip(held[:final], found, strict=False)
            if mark.status != "admitted"
        ]
        if gaps:
            holes[key] = len(gaps)
    for period, table in tables.items():
        write_gz(HERE / f"marks-{period}.csv.gz", table.getvalue())
    write_gz(HERE / "filings.json.gz", json.dumps(digests, indent=0) + "\n")
    ends: Counter[str] = Counter()
    for year, key in members:
        if year >= int(LAST[:4]):
            continue
        first, last = (
            marks[f"{y}-06"].get(key, Mark("missing")).price is not None
            for y in (year, year + 1)
        )
        ends[
            {
                (True, True): "both",
                (True, False): "first only",
                (False, True): "last only",
                (False, False): "neither",
            }[first, last]
        ] += 1
    coverage = {
        "adr": "ADR-474",
        "months": [months[0], months[-1], len(months)],
        "documents": len(paths),
        "holdings_read": sum(len(rows) for rows in by_month.values()),
        "holdings_dropped_as_unbound": dropped,
        "classes": len(classes),
        "class_months": sum(status.values()),
        "status": dict(sorted(status.items())),
        "months_without_any_filing": [m for m in months if not by_month.get(m)],
        "june_endpoints_of_yearly_cohorts": dict(sorted(ends.items())),
        "never_seen": unseen,
        "last_observed_when_before_the_last_month": dict(sorted(last_seen.items())),
        "last_admitted_when_before_the_last_month": dict(sorted(last_admitted.items())),
        "months_not_admitted_before_last_mark": dict(
            sorted(holes.items(), key=lambda kv: (-kv[1], kv[0]))
        ),
    }
    (HERE / "coverage.json").write_text(json.dumps(coverage, indent=1) + "\n")
    print(
        json.dumps(
            {
                k: coverage[k]
                for k in (
                    "documents",
                    "holdings_read",
                    "holdings_dropped_as_unbound",
                    "status",
                    "june_endpoints_of_yearly_cohorts",
                )
            }
        )
    )


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
