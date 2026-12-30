"""How far did Gentex's sales end from its own forecasts? (FINDING-615, rule.md)

python3 -I forecasts.py forecasts.csv
"""

import csv
import sys
from statistics import median

FORECAST_2027 = 2850.0
PAGE_2027 = 2756.0


def middle(row: dict[str, str]) -> float:
    ends = (float(row["first_low"]) + float(row["first_high"])) / 2
    if not row["first_base_low"]:
        return ends
    base = (float(row["first_base_low"]) + float(row["first_base_high"])) / 2
    return base * (1 + ends / 100)


def main(path: str) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    table = []
    cuts: list[float] = []
    for row in rows:
        first = middle(row)
        january = (float(row["january_low"]) + float(row["january_high"])) / 2
        actual = float(row["actual"])
        own = actual - float(row["bought"])
        ahead = row["first_release"][:4] < row["year"]
        table.append(
            (row, ahead, actual / first - 1, own / first - 1, actual / january - 1)
        )
        cuts += [january / first - 1] if ahead else []
        print(
            f"{row['year']} first {first:6.0f} {actual / first - 1:+6.1%} "
            f"own {own / first - 1:+6.1%} | January {january:6.0f} "
            f"{actual / january - 1:+6.1%} own {own / january - 1:+6.1%} "
            f"{'a year ahead' if ahead else 'same year':12s} {row['note']}"
        )
    calm = [t for t in table if not "2020" <= t[0]["year"] <= "2022"]
    for name, chosen in (
        ("all years", table),
        ("without 2020-22", calm),
        ("a year ahead", [t for t in table if t[1]]),
        ("a year ahead, without 2020-22", [t for t in calm if t[1]]),
    ):
        for label, column in (("as reported", 2), ("without purchase", 3)):
            gaps = [t[column] for t in chosen]
            miss = median(gaps)
            sales = FORECAST_2027 * (1 + miss)
            print(
                f"{name}, {label}: n {len(gaps)}, median {miss:+.1%}, "
                f"below {sum(g < 0 for g in gaps)}, 2027 {sales:.0f}, "
                f"against the page {sales / PAGE_2027 - 1:+.1%}"
            )
    print("Not in the rule, looked at afterwards:")
    miss = median(t[4] for t in table)
    print(f"January ranges: median {miss:+.1%}, 2027 {FORECAST_2027 * (1 + miss):.0f}")
    lower = sum(c < -0.005 for c in cuts)
    print(
        f"January below the first forecast: {lower} of {len(cuts)}, {median(cuts):+.1%}"
    )


if __name__ == "__main__":
    main(sys.argv[1])
