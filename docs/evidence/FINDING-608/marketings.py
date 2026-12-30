"""ADR-595. Offline only. Run beside the published issue receipt."""

import re
from datetime import date, timedelta
from pathlib import Path


def extract(report, day):
    """Read only the current US table, excluding subsequent revised tables."""
    release = f"Released {day:%B} {day.day}, {day.year}, by the National Agricultural Statistics Service"
    heading = f"\n1,000+ Capacity Feedlots - United States: {day:%B} 1, {day.year - 1} and {day.year}"
    if release not in " ".join(report.split()) or report.count(heading) != 1:
        raise ValueError(f"{day} issue identity or scope")
    table = report.split(heading)[1].split("Other disappearance during")[0]
    month = day.replace(day=1) - timedelta(days=1)
    if "Percent of" not in table or "previous year" not in table:
        raise ValueError(f"{day} missing annual comparison")

    def index(label):
        pattern = rf"^{label} during {month:%B} [ .]+:\s*[\d,]+\s+[\d,]+\s+(\d+)\s*$"
        (value,) = re.findall(pattern, table, re.MULTILINE)
        return int(value)

    placement = index("Placed on feed") if day < date(2018, 8, 1) else None
    return placement, index("Fed cattle marketed")


def pairs(rows):
    if [day.strftime("%Y-%m") for day, _, _ in rows] != [
        f"{2014 + i // 12}-{i % 12 + 1:02}" for i in range(60)
    ]:
        raise ValueError("require exactly the 60 ordered original issues")
    errors = []
    for (day, placement, marketing), (later, _, actual) in zip(rows[:55], rows[5:]):
        target = later.replace(day=1) - timedelta(days=1)
        if day >= target.replace(day=1):
            raise ValueError("target already started")
        # Subtracting 100 from both indexes cancels in each difference.
        errors.append((abs(placement - actual), abs(marketing - actual)))
    return errors


def compare(errors):
    return (
        sum(a - b for a, b in errors) < 0
        and sum((a < b) - (a > b) for a, b in errors) > 0
    )


if __name__ == "__main__":
    rows = []
    for line in Path(__file__).with_name("issues.md").read_text().splitlines():
        if line.startswith("| [201"):
            _, link, p, m, digest, _ = map(str.strip, line.split("|"))
            rows.append((date.fromisoformat(link[1:11]), int(p) if p else None, int(m)))
    results = pairs(rows)
    print("absolute error totals", *map(sum, zip(*results)))
    print(
        "wins ties losses",
        *(
            sum(test(a, b) for a, b in results)
            for test in (int.__lt__, int.__eq__, int.__gt__)
        ),
    )
    print("pass", compare(results))
