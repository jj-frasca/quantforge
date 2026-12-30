"""Pool Corporation's February profit forecasts against results. Usage: record.py forecasts.csv."""

import csv
import statistics
import sys

normal, below = [], 0
with open(sys.argv[1], encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        tax = float(row["tax_in_forecast"])
        low, high = float(row["low"]) - tax, float(row["high"]) - tax
        result = float(row["result_without_tax"])
        miss = result / ((low + high) / 2) - 1
        place = "below" if result < low else "above" if result > high else "inside"
        print(
            f"{row['year']}: {low:.2f} to {high:.2f}, result {result:.2f}, {miss:+.1%}, {place}"
        )
        if row["year"] not in {"2020", "2021", "2022"}:
            normal.append(miss)
            below += place == "below"
print(
    f"without 2020-2022: median {statistics.median(normal):+.1%}, below {below} of {len(normal)}"
)
