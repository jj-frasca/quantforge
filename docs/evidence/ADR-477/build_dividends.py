"""Quarterly dividends per share for every ADR-467 class.

From backend/: ``PYTHONPATH=.:../docs/evidence/ADR-476:../docs/evidence/ADR-474 uv run python
../docs/evidence/ADR-477/build_dividends.py <dir>`` where ``<dir>`` is fetch_facts.py's output.

Writes dividends.csv.gz (per share, on the share basis after the last split) and summary.json.
"""

import csv
import gzip
import io
import json
import pathlib
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date
from math import prod

from build_panel import cohorts, held_months
from build_separations import load_marks, load_splits

from app.data.dividends import (
    Fact,
    in_dollars,
    month_near,
    on_final_basis,
    quarterly_dividends,
    replace_quarters,
)
from app.research.cross_sectional.adr454_classes import class_keys, load_class_links

HERE = pathlib.Path(__file__).resolve().parent
ADR454 = HERE.parent / "ADR-454"
PER_SHARE = (
    "CommonStockDividendsPerShareDeclared",
    "CommonStockDividendsPerShareCashPaid",
)
TOTALS = (
    "PaymentsOfDividendsCommonStock",
    "PaymentsOfOrdinaryDividends",
    "PaymentsOfDividends",
)
SHARES = (
    "WeightedAverageNumberOfSharesOutstandingBasic",
    "WeightedAverageNumberOfShareOutstandingBasicAndDiluted",
)
REVIEW_ABOVE = 0.05
UNSUPPORTED = (
    0.02  # share of the price, for the rest of a year total that no quarter shows
)
LAST_FILING = (
    6  # months after the last mark; later ones can be on an unknown share basis
)
SAME = 0.1


def month_number(month: str) -> int:
    return int(month[:4]) * 12 + int(month[5:])


def read_facts(raw: list[dict[str, dict]], tag: str, last: str) -> list[Fact]:
    return [
        Fact(
            date.fromisoformat(x["start"]),
            date.fromisoformat(x["end"]),
            float(x["val"]),
            date.fromisoformat(x["filed"]),
        )
        for registrant in raw
        for unit in registrant.get(tag, {}).values()
        for x in unit
        if "start" in x
        and month_number(x["filed"][:7]) <= month_number(last) + LAST_FILING
    ]


def share_count(value: float) -> float:
    """Some filers tag shares in thousands or millions. No index member has under ten million."""
    if value < 2e4:
        return value * 1e6
    return value * 1e3 if value < 1e7 else value


def cash_per_share(
    raw: list[dict[str, dict]], tag: str, splits: list[tuple[date, float]], last: str
) -> list[Fact]:
    """Cash dividends divided by the average shares of the same period, on the final basis."""
    exact, near = {}, {}
    for name in SHARES:
        for f in sorted(read_facts(raw, name, last), key=lambda f: f.filed):
            if f.value > 0:
                later = prod(ratio for when, ratio in splits if when > f.filed)
                count = share_count(f.value) * later
                exact.setdefault((f.start, f.end), count)
                near.setdefault(f.month, count)
    out = []
    for f in read_facts(raw, tag, last):
        count = exact.get((f.start, f.end)) or near.get(month_near(near, f.month) or "")
        if count and f.value >= 0:
            out.append(replace(f, value=f.value / count))
    return out


def later_splits(splits: list[tuple[date, float]], filed: str) -> float:
    return prod(ratio for when, ratio in splits if when > date.fromisoformat(filed))


def with_filing(
    value: float, entry: dict, splits: list[tuple[date, float]], price: float
) -> float:
    """The quarter's dividend on the final basis, given what a filing says was declared."""
    basis = later_splits(splits, entry["filed"])
    if "regular" in entry:
        return (entry["amount"] + entry["regular"]) / basis
    filed = entry["amount"] / basis
    # Cash divided by average shares misses a filed amount by a little.
    if not -0.02 * filed <= value - filed <= REVIEW_ABOVE * price:
        raise ValueError(f"tagged {value} does not contain the filed amount: {entry}")
    return value


def main(facts: pathlib.Path) -> None:
    years = json.loads((ADR454 / "membership-2011-2026.json").read_text())["years"]
    membership = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in years.items()}
    keys = class_keys(membership, load_class_links(ADR454 / "class-links.json"))
    marks = load_marks()
    splits: dict[str, list[tuple[date, float]]] = defaultdict(list)
    for (key, by), ratio in load_splits().items():
        splits[key].append((date(int(by[:4]), int(by[5:]), 1), ratio))

    filings = json.loads((HERE / "reviewed.json").read_text())
    reviewed = {(e["class_key"], e["quarter_end"]): e for e in filings["dividends"]}
    periods: dict[str, list[dict]] = defaultdict(list)
    for entry in filings["periods"]:
        periods[entry["class_key"]].append(entry)

    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(["class_key", "quarter_end", "dividend", "source", "status"])
    quarters: dict[str, dict[str, str]] = {}
    agree: Counter[str] = Counter()
    for key in sorted(set(keys.by_row.values())):
        paths = [facts / f"{int(c):010d}.json" for c in keys.ciks[key]]
        raw = [json.loads(p.read_text()) for p in paths if p.exists()]
        prices = {
            m: p / prod(r for when, r in splits[key] if f"{when:%Y-%m}" > m)
            for m, p in marks.get(key, {}).items()
        }
        if not prices:
            continue
        first, last = min(prices), max(prices)
        tagged = [
            on_final_basis(read_facts(raw, t, last), splits[key]) for t in PER_SHARE
        ]
        cash = [cash_per_share(raw, t, splits[key], last) for t in TOTALS]
        rows = quarterly_dividends([*tagged, *cash])
        filed: set[str] = set()
        for entry in periods.pop(key, []):
            basis = later_splits(splits[key], entry["filed"])
            stated = {m: v / basis for m, v in entry["quarters"].items()}
            rows = replace_quarters(rows, stated)
            filed |= set(stated)
        by_tag, by_cash = quarterly_dividends(tagged), quarterly_dividends(cash)

        def seen(found: dict[str, float], month: str, value: float) -> bool:
            near = month_near(found, month)
            return near is not None and abs(found[near] - value) <= SAME * value

        quarters[key] = {}
        for month, value in rows.items():
            # A CIK can pass to another company after the class ends.
            if not month_number(first) <= month_number(month) <= month_number(last) + 2:
                continue
            # The price before the payment: a special dividend or a crash can halve it.
            price = max(
                (
                    p
                    for m, p in prices.items()
                    if -3 <= month_number(m) - month_number(month) <= 0
                ),
                default=prices[
                    min(
                        prices, key=lambda m: abs(month_number(m) - month_number(month))
                    )
                ],
            )
            sources = seen(by_tag, month, value) + 2 * seen(by_cash, month, value)
            source = ("year total", "per share", "cash", "both")[sources]
            if month in filed:
                source = "filing"
            elif (key, month) in reviewed:
                value = with_filing(
                    value, reviewed.pop((key, month)), splits[key], price
                )
                source = "filing"
            else:
                value = in_dollars(value, price)
            limit = UNSUPPORTED if source == "year total" else REVIEW_ABOVE
            large = value > limit * price and source not in ("both", "filing")
            status = "review" if large else "used"
            if by_tag and by_cash and value > 0:
                agree[source] += 1
            quarters[key][month] = status
            writer.writerow([key, month, f"{value:.6g}", source, status])
    if reviewed or periods:
        raise ValueError(f"no such class or quarter: {list(reviewed)} {list(periods)}")
    (HERE / "dividends.csv.gz").write_bytes(
        gzip.compress(table.getvalue().encode(), compresslevel=9, mtime=0)
    )

    held = held_months(cohorts())
    count: Counter[str] = Counter()
    for year, key in cohorts():
        months = [m for m in held[key] if f"{year}-06" < m <= f"{year + 1}-06"]
        if year < 2026 and months:
            found = [s for m, s in quarters.get(key, {}).items() if m in months]
            label = min(len(found), 4)
            count["review" if "review" in found else f"{label} quarters"] += 1
    summary = {
        "adr": "ADR-477",
        "memberships_by_quarters_found": dict(sorted(count.items())),
        "support_for_each_paying_quarter": dict(sorted(agree.items())),
    }
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
