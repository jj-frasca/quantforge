"""How close is Progress's first forecast for a fiscal year? (FINDING-619, rule.md)

python3 -I forecasts.py forecasts.csv
"""

import csv
import sys
from statistics import median


def gap(row: dict[str, str], name: str) -> float | None:
    if not row[f"{name}_low"]:
        return None
    centre = (float(row[f"{name}_low"]) + float(row[f"{name}_high"])) / 2
    return float(row[name]) / centre - 1


def main(path: str) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        gaps = [gap(row, name) for name in ("sales", "cash")]
        shown = [f"{g:+.1%}" if g is not None else "none" for g in gaps]
        print(f"{row['year']} sales {shown[0]}, cash {shown[1]} {row['bought']}")
    clean = [r for r in rows if not r["bought"]]
    for name in ("sales", "cash"):
        for label, chosen in (("no purchase", clean), ("all", rows)):
            found = [g for r in chosen if (g := gap(r, name)) is not None]
            low = sum(
                float(r[name]) < float(r[f"{name}_low"])
                for r in chosen
                if r[f"{name}_low"]
            )
            print(
                f"{name}, {label}: n {len(found)}, median {median(found):+.1%}, "
                f"{min(found):+.1%} to {max(found):+.1%}, below the range {low}"
            )


if __name__ == "__main__":
    main(sys.argv[1])
