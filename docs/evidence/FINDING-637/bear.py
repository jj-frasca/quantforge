"""Do the bear cases cover a recession like 2008 and 2009? (FINDING-637, rule.md)

python3 -I bear.py

Reads slump.csv ($M, fiscal years 2007 and 2010 as rule.md defines them) and each page's inputs.json.
"""

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EQUITY = HERE.parents[1] / "equity"
DATES = ("2026-12-23", "2026-12-24", "2026-12-28")

worse = []
with (HERE / "slump.csv").open() as handle:
    rows = list(csv.DictReader(handle))
print(
    "symbol | sales 2007 to 2010, % | profit kept, % | bear case keeps, % | worst year kept, %"
)
for row in rows:
    paths = [EQUITY / f"{row['symbol']}-{date}" / "inputs.json" for date in DATES]
    page = json.loads(next(path for path in paths if path.exists()).read_text())
    bear = page["cases"]["bear"]
    kept_bear = (
        100
        * (1 + bear["revenue_growth"]) ** 3
        * bear["final_margin"]
        / page["current_margin"]
    )
    start = float(row["profit_2007"])
    kept = 100 * float(row["profit_2010"]) / start
    sales = 100 * (float(row["sales_2010"]) / float(row["sales_2007"]) - 1)
    if kept < kept_bear:
        worse.append(row["symbol"])
    low = 100 * float(row["worst_profit"]) / start
    print(
        f"{row['symbol']:6}| {sales:+6.0f} | {kept:6.0f} | {kept_bear:5.0f} | {low:6.0f} ({row['worst_year']})"
    )
print(
    f"worse than the bear case: {len(worse)} of {len(rows)}, {100 * len(worse) / len(rows):.0f} %: {', '.join(worse)}"
)
print(f"SEI like for like keeps {100 * 315.4 / 419.6:.0f} %")
