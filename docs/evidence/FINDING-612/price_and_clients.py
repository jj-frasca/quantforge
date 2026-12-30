"""Did H&R Block lose more clients when it raised prices more? (FINDING-612). Reads two small tables.

python3 price_and_clients.py
"""

import csv
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path: Path, column: str) -> dict[int, float]:
    with open(path) as f:
        return {int(r["season"]): float(r[column]) for r in csv.DictReader(f)}


def slope(x: list[float], y: list[float]) -> tuple[float, float]:
    """Least-squares slope and correlation."""
    mx, my = sum(x) / len(x), sum(y) / len(y)
    xy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    xx, yy = sum((a - mx) ** 2 for a in x), sum((b - my) ** 2 for b in y)
    return xy / xx, xy / (xx * yy) ** 0.5


def chance(x: list[float], y: list[float]) -> float:
    """Share of all orderings of `y` with a slope at least this far below zero."""
    seen = slope(x, y)[0]
    mx = sum(x) / len(x)
    xx = sum((a - mx) ** 2 for a in x)
    centred = [(a - mx) / xx for a in x]
    hits = total = 0
    for order in itertools.permutations(y):
        total += 1
        hits += sum(a * b for a, b in zip(centred, order)) <= seen + 1e-12
    return hits / total


def main() -> None:
    price = read(HERE / "prices.csv", "price_change")
    gap = read(HERE.parent / "FINDING-512" / "assisted.csv", "gap")
    clients = read(HERE.parent / "FINDING-512" / "assisted.csv", "hrb_assisted_change")
    print("season  price  gap  own clients")
    for y in sorted(price):
        print(f"{y}  {price[y]:+.1f}  {gap[y]:+.1f}  {clients[y]:+.1f}")
    groups = {
        "all ten": sorted(price),
        "without 2014": [y for y in sorted(price) if y != 2014],
        "without 2014 to 2016": [y for y in sorted(price) if y > 2016],
        "2023 to 2026": [y for y in sorted(price) if y >= 2023],
    }
    for name, years in groups.items():
        b, r = slope([price[y] for y in years], [gap[y] for y in years])
        line = (
            f"{name}: {b:+.2f} points of clients a point of price, correlation {r:+.2f}"
        )
        if 5 <= len(years) <= 9:
            line += f", chance {chance([price[y] for y in years], [gap[y] for y in years]):.2f}"
        print(line)
    every = sorted(price)
    leave = [
        slope([price[y] for y in every if y != z], [gap[y] for y in every if y != z])[0]
        for z in every
    ]
    print(f"leaving out any one season: {min(leave):+.2f} to {max(leave):+.2f}")


if __name__ == "__main__":
    main()
