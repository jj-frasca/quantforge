"""What waiting for a page's target price costs (FINDING-611). Arithmetic on the published pages; reads no price history.

python3 waiting.py ../../equity/companies.json
"""

import json
import math
import random
import statistics
import sys

INDEX = (0.065, 0.08)
SWINGS = (0.25, 0.35, 0.45)
YEARS = 3


def below(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def reached(fall: float, growth: float, swing: float, years: float) -> float:
    """Chance that a price growing at `growth` a year touches `fall` below today within `years`."""
    if fall <= 0:
        return 1.0
    b, m = math.log(1 - fall), math.log(1 + growth) - swing**2 / 2
    s = swing * math.sqrt(years)
    return below((b - m * years) / s) + math.exp(2 * m * b / swing**2) * below(
        (b + m * years) / s
    )


def years_waited(fall: float, growth: float, swing: float, limit: float) -> float:
    """Average years until the price is touched or the reader gives up."""
    steps = 300
    left = [
        1 - reached(fall, growth, swing, limit * (i + 0.5) / steps)
        for i in range(steps)
    ]
    return limit * sum(left) / steps


def simulated(
    fall: float, growth: float, swing: float, limit: float
) -> tuple[float, float]:
    rng = random.Random(611)
    paths, days = 3000, 252
    hits, waited = 0, 0.0
    step = (math.log(1 + growth) - swing**2 / 2) / days
    noise = swing / math.sqrt(days)
    for _ in range(paths):
        x, n = 0.0, int(limit * days)
        for day in range(1, n + 1):
            x += step + noise * rng.gauss(0, 1)
            if x <= math.log(1 - fall):
                hits += 1
                break
        waited += day / days
    return hits / paths, waited / paths


def main() -> None:
    with open(sys.argv[1]) as f:
        pages = json.load(f)["companies"]
    falls = sorted(
        1 - p["ceiling"] / p["price"] for p in pages if p["ceiling"] < p["price"]
    )
    print(f"{len(pages)} pages; {len(falls)} would earn 10 % only at a lower price")
    deciles = statistics.quantiles(falls, n=10)
    print("fall needed, by tenths:", [f"{d:.0%}" for d in deciles])
    for bar in INDEX:
        n = sum(p["base"] < bar for p in pages)
        print(f"base case under {bar:.1%} a year: {n} pages")

    print("\nfall  swing  chance in 1 and 3 years, years waited (limit 3)")
    for fall in (0.10, 0.20, 0.30, 0.50):
        for swing in SWINGS:
            one, three = (reached(fall, INDEX[0], swing, t) for t in (1, YEARS))
            wait = years_waited(fall, INDEX[0], swing, YEARS)
            print(f"{fall:.0%}   {swing:.0%}   {one:.0%}  {three:.0%}  {wait:.1f}")

    chances = [reached(f, INDEX[0], 0.35, YEARS) for f in falls]
    waits = [years_waited(f, INDEX[0], 0.35, YEARS) for f in falls]
    print(f"\nall {len(falls)} pages at a swing of 35 %:", end=" ")
    print(
        f"average chance {statistics.mean(chances):.0%}, {statistics.mean(waits):.1f} years"
    )

    print("\ncheck by simulation (fall 20 %, swing 35 %), daily closes:")
    hit, wait = simulated(0.20, INDEX[0], 0.35, YEARS)
    print(f"chance {hit:.0%}, {wait:.1f} years")


if __name__ == "__main__":
    main()
