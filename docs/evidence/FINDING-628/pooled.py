"""How far do yearly results end from the first forecast? (FINDING-628)

Usage: pooled.py  (reads the three saved tables beside it)
"""

import csv
import statistics
from collections import defaultdict
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1]
BOOM = {2020, 2021, 2022}


def rows(finding: str) -> list[tuple[str, int, float, bool]]:
    found = []
    with (EVIDENCE / finding / "forecasts.csv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            tax = float(row.get("tax_in_forecast") or 0)
            low, high = float(row["low"]) - tax, float(row["high"]) - tax
            result = float(row.get("result") or row["result_without_tax"])
            miss = result / ((low + high) / 2) - 1
            found.append(
                (row.get("company") or "Pool", int(row["year"]), miss, result < low)
            )
    return [r for r in found if r[1] >= 2019 and r[0] != "Deluxe"]


def describe(label: str, sample: list[tuple[str, int, float, bool]]) -> None:
    misses = [r[2] for r in sample]
    print(
        f"{label}: {len(sample)} forecasts, median {statistics.median(misses):+.1%},"
        f" below the range {sum(r[3] for r in sample) / len(sample):.0%},"
        f" middle size {statistics.median(map(abs, misses)):.1%},"
        f" more than 10 % below {sum(m < -0.1 for m in misses)}"
        f" ({sum(m < -0.1 for m in misses) / len(sample):.0%}),"
        f" more than 10 % above {sum(m > 0.1 for m in misses) / len(sample):.0%}"
    )


new = rows("FINDING-628")
by_company = defaultdict(list)
for r in new:
    by_company[r[0]].append(r)
for company, sample in by_company.items():
    misses = [r[2] for r in sample]
    print(
        f"{company}: {len(sample)}, below {sum(r[3] for r in sample)},"
        f" median {statistics.median(misses):+.1%}, {min(misses):+.1%} to {max(misses):+.1%} | "
        + ", ".join(f"{r[1]} {r[2]:+.0%}" for r in sample)
    )
pooled = new + rows("FINDING-626") + rows("FINDING-627")
print(f"companies {len({r[0] for r in pooled})}")
describe("all", pooled)
quiet = [r for r in pooled if r[1] not in BOOM]
describe("without 2020-2022", quiet)
for year in sorted({r[1] for r in pooled}):
    describe(str(year), [r for r in pooled if r[1] == year])
worst = {c: sum(r[2] < -0.1 for r in quiet if r[0] == c) for c in {r[0] for r in quiet}}
print(
    "quiet years more than 10 % below:", {c: n for c, n in sorted(worst.items()) if n}
)
