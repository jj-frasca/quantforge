"""How close is Bright Horizons' first forecast for a year? (FINDING-620, rule.md)

python3 -I forecasts.py forecasts.csv
"""

import csv
import sys
from statistics import median

SALES_2026 = 3070.0
BASE_GROWTH = 1.04


def ends(row: dict[str, str], prefix: str) -> tuple[float, float] | None:
    unit = row["eps_unit"] if prefix else row["unit"]
    if unit == "none":
        return None
    low, high = float(row[f"{prefix}low"]), float(row[f"{prefix}high"])
    if unit == "percent":
        base = float(row[f"{prefix}base"])
        return base * (1 + low / 100), base * (1 + high / 100)
    return low, high


def main(path: str) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for prefix, name, actual in (
        ("", "sales", "actual"),
        ("eps_", "per share", "eps"),
    ):
        gaps, places = [], []
        for row in rows:
            pair = ends(row, prefix)
            if pair is None:
                print(f"{row['year']} {name}: no forecast")
                continue
            value = float(row[actual])
            gap = value / (sum(pair) / 2) - 1
            place = "below" if value < pair[0] else "above" if value > pair[1] else "in"
            print(
                f"{row['year']} {name} {pair[0]:.2f} to {pair[1]:.2f}: "
                f"{value:.2f} {gap:+.1%} {place} {row['group']}"
            )
            if row["group"] == "main":
                gaps.append(gap)
                places.append(place)
        counts = {p: places.count(p) for p in ("below", "in", "above")}
        print(
            f"{name}: n {len(gaps)}, median {median(gaps):+.1%}, "
            f"{min(gaps):+.1%} to {max(gaps):+.1%}, {counts}"
        )
    print(f"the page has {SALES_2026 * BASE_GROWTH:.0f} for 2027")


if __name__ == "__main__":
    main(sys.argv[1])
