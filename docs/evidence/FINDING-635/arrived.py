"""Did signed revenue arrive? (FINDING-635)

python3 -I arrived.py

Figures in $M: signed revenue at each year end, and revenue of the following years from container ships.
"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name: str) -> list[dict[str, str]]:
    with (HERE / name).open() as handle:
        return list(csv.DictReader(handle))


revenue = {
    (r["company"], int(r["year"])): float(r["revenue"]) for r in rows("revenue.csv")
}
backlog = {(r["company"], int(r["year_end"])): r for r in rows("backlog.csv")}


def gap(company: str, years: tuple[int, ...], signed: str) -> str:
    """Revenue against the amount signed for those years, in per cent."""
    if not signed or any((company, y) not in revenue for y in years):
        return "-"
    return f"{100 * (sum(revenue[company, y] for y in years) / float(signed) - 1):.1f}"


print(
    "company, year end | revenue against signed, %: next year, two after, two after that | rest after a year, %"
)
for (company, year), row in backlog.items():
    gaps = [
        gap(company, (year + 1,), row["first_year"]),
        gap(company, (year + 2, year + 3), row["next_two"]),
        gap(company, (year + 4, year + 5), row["following_two"]),
    ]
    rest = float(row["total"]) - float(row["first_year"])
    after = backlog.get((company, year + 1))
    kept = f"{100 * (float(after['total']) / rest - 1):.1f}" if after else "-"
    print(company, year, "|", ", ".join(gaps), "|", kept)

# A loss like 2016's on what is signed beyond 2027. Total in September 2026, 2027, a quarter of 2026.
later = 4633.0 - 1013.0 - 945.8 / 4
lost = 0.212 * later
per_share = lost / 18.5
print(f"signed beyond 2027 {later:.0f}, lost {lost:.0f}, a share ${per_share:.0f}")
print(
    f"base return with it, % {100 * (((250.0 - per_share) / 150.70) ** (1 / 3) - 1):.1f}"
)
