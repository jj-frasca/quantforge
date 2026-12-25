"""Price every distribution in distributions.json with ADR-474 observations of the company received.

From backend/: ``PYTHONPATH=.:../docs/evidence/ADR-474 uv run python
../docs/evidence/ADR-476/build_separations.py <dir>`` where ``<dir>`` holds ADR-474's filings.

Writes separations.json beside this file. Prices only: it reads no fundamental and forms no portfolio.
"""

import csv
import gzip
import json
import pathlib
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction

from build_panel import read_filing

from app.data.fund_mark_panel import Observation, bound_observations
from app.data.fund_schedules import ImpliedPrice, admit_mark

HERE = pathlib.Path(__file__).resolve().parent
ADR474, ADR475 = HERE.parent / "ADR-474", HERE.parent / "ADR-475"

WIDEST_BAND = 0.05


def load_marks() -> dict[str, dict[str, float]]:
    marks: dict[str, dict[str, float]] = defaultdict(dict)
    for path in sorted(ADR474.glob("marks-*.csv.gz")):
        with gzip.open(path, "rt") as handle:
            for row in csv.DictReader(handle):
                marks[row["class_key"]][row["month"]] = float(row["price"])
    return marks


def load_splits() -> dict[tuple[str, str], float]:
    accepted = json.loads((ADR475 / "splits.json").read_text())["accepted"]
    reviewed = json.loads((ADR475 / "reviewed.json").read_text())["splits"]
    found = {(e["class_key"], e["by"]): float(e["ratio"]) for e in accepted}
    return found | {
        (e["class_key"], e["by"]): float(Fraction(e["ratio"])) for e in reviewed
    }


def priced(
    rows: list[Observation], entry: dict[str, str]
) -> list[tuple[str, ImpliedPrice]]:
    return [
        (o.family, o.implied)
        for o in rows
        if o.issuer in [entry["child"], *entry.get("child_aliases", [])]
        and (not entry["child_class"] or o.share_class == entry["child_class"])
    ]


def main(corpus: pathlib.Path) -> None:
    marks, splits = load_marks(), load_splits()
    wanted = []
    table = json.loads((HERE / "distributions.json").read_text())["distributions"]
    for entry in table:
        steps = []
        for key, path in marks.items():
            ticker = key.split(":")[1].split("@")[0]
            before = [m for m in path if m < entry["month"]]
            after = [m for m in path if m >= entry["month"]]
            if ticker == entry["parent"] and before and after:
                steps.append((key, max(before), min(after)))
        wanted.append((entry, steps))
    months = {by for _, steps in wanted for _, _, by in steps}

    observed = defaultdict(list)
    paths = sorted(corpus.iterdir())
    with ProcessPoolExecutor() as pool:
        for month, _, rows in pool.map(read_filing, paths, chunksize=4):
            if month in months:
                observed[month] += rows
    bound = {month: bound_observations(rows) for month, rows in observed.items()}

    out, status = [], Counter()
    for entry, steps in wanted:
        if not steps:
            status["parent not held over the month"] += 1
        for key, after, by in steps:
            rows = priced(bound[by], entry)
            unverified = not rows
            if unverified:
                # A small new company can sit among holdings that only one family lists.
                rows = priced(observed[by], entry)
            mark = admit_mark(rows)
            price, kind = mark.price, mark.status
            if price is None and kind != "conflict" and rows:
                best = min((p for _, p in rows), key=lambda p: p.band)
                price = best.price if best.band <= WIDEST_BAND * best.price else None
                unverified = unverified or kind == "missing"
            if unverified and price is not None:
                kind = "unverified"
            filed = entry.get("filed_child_price")
            if price is None and filed and filed["month"] == by:
                price, kind = float(Fraction(filed["price"])), "filing"
            status[kind] += 1
            pre, post = marks[key][after], marks[key][by] * splits.get((key, by), 1.0)
            ratio = float(Fraction(entry["ratio"]))
            if entry.get("counts_shares_after_split"):
                ratio *= splits[key, by]
            value = None if price is None else ratio * price
            out.append(
                {
                    "class_key": key,
                    "after": after,
                    "by": by,
                    "child": " ".join([entry["child"], entry["child_class"]]).strip(),
                    "ratio": entry["ratio"],
                    "child_price": None if price is None else round(price, 4),
                    "child_price_status": kind,
                    "value_per_old_share": None if value is None else round(value, 4),
                    "value_share_of_old_price": None
                    if value is None
                    else round(value / pre, 4),
                    "parent_change": round(post / pre, 4),
                    "source": entry["source"],
                }
            )
    text = {"adr": "ADR-476", "separations": out}
    (HERE / "separations.json").write_text(json.dumps(text, indent=1) + "\n")
    print(len(out), dict(status))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
