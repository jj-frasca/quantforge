"""Does an unusual margin last three years? All listed companies, SEC filings only (ADR-496).

No price, return, order or signal. From backend/, after `dossier_base_rates.py fetch <folder>`:
    PYTHONPATH=. uv run python scripts/margin_persistence.py build <folder> <margins.json.gz>
    PYTHONPATH=. uv run python scripts/margin_persistence.py report <margins.json.gz>
To repeat it with the dossiers' own rules (software taken off, more tags accepted), add
    PYTHONPATH=. uv run python scripts/margin_persistence.py fetch-dossier-tags <folder>
and use `build-dossier-tags` in place of `build`.
"""

import gzip
import json
import sys
from collections import defaultdict
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median

from app.research.equity import base_rates as br
from app.research.equity.margin_history import (
    DOSSIER_TAGS,
    Later,
    dossier_earnings,
    halfway,
    persistence,
    without_later,
)
from app.research.equity.sec_frames import fetch_frame

YEARS = range(2009, 2026)
TAGS = (
    *br.REVENUE,
    *br.OPERATING_CASH,
    *br.CAPITAL_SPENDING,
    *br.STOCK_PAY,
    *br.INTEREST,
    *br.EXCLUDED_IF_REPORTED,
)


def fetch_dossier_tags(folder: Path) -> None:
    jobs = [(folder, tag, year) for tag in DOSSIER_TAGS for year in YEARS]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: fetch_frame(*job), jobs))


def build(folder: Path, *, dossier_tags: bool = False) -> dict[int, dict[int, float]]:
    earnings = dossier_earnings if dossier_tags else br.owner_earnings
    values: dict[int, dict[int, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    for tag in (*TAGS, *DOSSIER_TAGS) if dossier_tags else TAGS:
        for year in YEARS:
            for row in json.loads((folder / f"{tag}_{year}.json").read_text())["data"]:
                values[row["cik"]][year][tag] = float(row["val"])
    margins: dict[int, dict[int, float]] = {}
    low, high = br.REVENUE_RANGE
    for cik, years in sorted(values.items()):
        if any(tag in row for row in years.values() for tag in br.EXCLUDED_IF_REPORTED):
            continue
        found = {
            year: round(r[1] / r[0], 5)
            for year, row in sorted(years.items())
            if (r := earnings(row)) is not None and low <= r[0] <= high
        }
        if found:
            margins[cik] = found
    return margins


def summary(rows: list[Later]) -> str:
    def points(pick: Callable[[Later], float]) -> str:
        return f"{median(pick(r) for r in rows) * 100:.1f}"

    latest = points(lambda r: abs(r.later - r.latest))
    average = points(lambda r: abs(r.later - r.average))
    between = points(lambda r: abs(r.later - halfway(r.latest, r.average)))
    start = points(lambda r: r.latest - r.average)
    end = points(lambda r: r.later - r.average)
    return (
        f"{len(rows)} cases; typical miss: latest year {latest}, average {average}, "
        f"halfway {between}; gap at the start {start}, three years later {end}"
    )


def main(argv: list[str]) -> None:
    match argv:
        case ["fetch-dossier-tags", folder]:
            fetch_dossier_tags(Path(folder))
        case ["build" | "build-dossier-tags" as command, folder, target]:
            margins = build(Path(folder), dossier_tags=command == "build-dossier-tags")
            text = json.dumps(margins, separators=(",", ":"))
            Path(target).write_bytes(gzip.compress(text.encode(), mtime=0))
        case ["report", source]:
            saved = json.loads(gzip.decompress(Path(source).read_bytes()))
            margins = {int(c): {int(y): m for y, m in v.items()} for c, v in saved.items()}
            rows = persistence(margins)
            above = [r for r in rows if r.latest > r.average]
            below = [r for r in rows if r.latest <= r.average]
            groups = {"all": rows, "latest above average": above, "latest below average": below}
            for year in sorted({r.year for r in above}):
                groups[f"above average in {year}"] = [r for r in above if r.year == year]
            print(len({r.cik for r in rows}), "companies")
            print(without_later(margins), "more cases have no margin three years later")
            for name, group in groups.items():
                if group:
                    print(f"{name}: {summary(group)}")
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
