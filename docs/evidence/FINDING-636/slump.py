"""Primerica's fund profit through falling markets (FINDING-636).

python3 -I slump.py

Figures in $M from the prospectus of 2010-03-31 and the annual reports; 2021 on as restated in 2024.
"""

import csv
from pathlib import Path

with (Path(__file__).resolve().parent / "funds.csv").open() as handle:
    rows = {int(r["year"]): r for r in csv.DictReader(handle)}
profit = {year: float(row["profit_before_tax"]) for year, row in rows.items()}


def change(a: int, b: int) -> float:
    return 100 * (profit[b] / profit[a] - 1)


for a, b in (
    (2007, 2008),
    (2007, 2009),
    (2007, 2010),
    (2007, 2012),
    (2007, 2017),
    (2021, 2022),
    (2021, 2023),
    (2021, 2024),
):
    print(f"profit {a} to {b}: {change(a, b):+.0f} %")
for year in (2008, 2009, 2010):
    row = rows[year]
    flow = float(row["inflows"]) - float(row["redemptions"])
    start = float(row["client_assets_start"])
    print(
        f"{year}: markets {100 * float(row['market_change']) / start:+.0f} %, net flow ${flow:.0f}M, {100 * flow / start:+.1f} %"
    )
print(
    f"life insurance 2008 without the one-off charge: {521.6 + 191.7:.0f} against 693"
)
