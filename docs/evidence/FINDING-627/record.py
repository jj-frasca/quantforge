"""Yearly forecasts against results for seven companies. Usage: record.py forecasts.csv."""

import csv
import statistics
import sys
from collections import defaultdict

rows = defaultdict(list)
with open(sys.argv[1], encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        low, high, result = (float(row[k]) for k in ("low", "high", "result"))
        miss = result / ((low + high) / 2) - 1
        rows[row["company"]].append(
            (int(row["year"]), miss, result < low, bool(row["note"]))
        )

for company, years in rows.items():
    misses = [miss for _, miss, _, _ in years]
    clean = [miss for _, miss, _, marked in years if not marked]
    below = sum(under for _, _, under, _ in years)
    judged = "judged" if len(years) >= 5 else "too few years"
    print(f"{company}: {len(years)} years, {judged}, below {below}")
    print("  " + ", ".join(f"{year} {miss:+.1%}" for year, miss, _, _ in years))
    print(
        f"  median {statistics.median(misses):+.1%}, unmarked {statistics.median(clean):+.1%}"
    )
