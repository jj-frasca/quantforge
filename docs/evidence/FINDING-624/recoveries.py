"""How much of each added dollar of sales Robert Half kept before tax. Usage: recoveries.py years.csv."""

import csv
import sys

with open(sys.argv[1], encoding="utf-8") as handle:
    rows = {
        int(r["year"]): (float(r["sales"]), float(r["pretax"]))
        for r in csv.DictReader(handle)
    }


def kept(first: int, last: int) -> tuple[float, float]:
    (s0, p0), (s1, p1) = rows[first], rows[last]
    return (p1 - p0) / (s1 - s0), (s1 / s0) ** (1 / (last - first)) - 1


for first in (2002, 2009, 2020):
    for years in (2, 3):
        share, growth = kept(first, first + years)
        print(f"{first}-{first + years}: kept {share:.1%}, sales {growth:+.1%} a year")

windows = [
    (y, *kept(y, y + 3))
    for y in rows
    if y + 3 in rows and rows[y + 3][0] > rows[y][0] * 1.05
]
best = max(windows, key=lambda w: w[1])
print(
    f"three-year windows with sales up over 5 %: {len(windows)}, best {best[0]}: {best[1]:.1%}"
)

SALES, BEFORE_TAX = 5298.2, 5298.2 * 0.022 / (1 - 0.35)
end = SALES * 1.05**3
for tax in (0.35, 0.27):
    needed = (end * 0.05 / (1 - tax) - BEFORE_TAX) / (end - SALES)
    print(f"tax {tax:.0%}: base case needs {needed:.1%}")
    for growth in (0.05, 0.0575, 0.075):
        added = SALES * (1 + growth) ** 3 - SALES
        margin = (BEFORE_TAX + added * 0.258) * (1 - tax) / (SALES + added)
        print(f"  sales {growth:+.2%}: margin {margin:.1%}")
