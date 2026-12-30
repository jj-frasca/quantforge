"""Do La-Z-Boy's margins land in the range it gives? (FINDING-618, rule.md)

python3 -I margins.py margins.csv
"""

import csv
import sys
from statistics import median

NEXT = (4.0, 5.5)  # fiscal 2027 Q3, release of 2026-11-17
NEXT_SALES = 515.0  # middle of $505M to $525M in the same release
LAST_SALES = 560.0  # assumption: last year's fourth quarter less the sold division


def main(path: str) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    gaps, places = [], []
    for row in rows:
        low, high = float(row["low"]), float(row["high"])
        margin = 100 * float(row["operating_income"]) / float(row["sales"])
        shown = round(margin, 1)
        place = "below" if shown < low else "above" if shown > high else "inside"
        gaps.append(margin - (low + high) / 2)
        places.append(place)
        print(
            f"{row['quarter']} {low:.1f} to {high:.1f}: {shown:.1f} "
            f"{place:6s} {gaps[-1]:+.1f}"
        )
    for name, n in (("all", len(gaps)), ("last eight", 8)):
        counts = {p: places[-n:].count(p) for p in ("below", "inside", "above")}
        print(f"{name}: n {n}, {counts}, median {median(gaps[-n:]):+.1f} points")

    profit = sum(float(r["operating_income"]) for r in rows[-2:])
    sales = sum(float(r["sales"]) for r in rows[-2:])
    print(f"first half of fiscal 2027: {100 * profit / sales:.2f} %")
    centre = sum(NEXT) / 2
    for margin in (NEXT[0], centre, centre + median(gaps[-8:])):
        for mark in (4.5, 5.0):
            whole = mark / 100 * (sales + NEXT_SALES + LAST_SALES)
            rest = whole - profit - margin / 100 * NEXT_SALES
            print(
                f"third quarter {margin:.1f} %, year {mark} %: "
                f"last quarter must earn {100 * rest / LAST_SALES:.1f} %"
            )


if __name__ == "__main__":
    main(sys.argv[1])
