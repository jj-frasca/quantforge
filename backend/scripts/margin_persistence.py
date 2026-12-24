"""Does an unusual margin last three years? All listed companies, SEC filings only (ADR-496).

No price, return, order or signal. From backend/, after `dossier_base_rates.py fetch <folder>`:
    PYTHONPATH=. uv run python scripts/margin_persistence.py build <folder> <margins.json.gz>
    PYTHONPATH=. uv run python scripts/margin_persistence.py report <margins.json.gz>
"""

import gzip
import json
import sys
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from statistics import median

from app.research.equity import base_rates as br
from app.research.equity.margin_history import Later, halfway, persistence

YEARS = range(2009, 2026)
TAGS = (
    *br.REVENUE,
    *br.OPERATING_CASH,
    *br.CAPITAL_SPENDING,
    *br.STOCK_PAY,
    *br.INTEREST,
    *br.EXCLUDED_IF_REPORTED,
)


def build(folder: Path) -> dict[int, dict[int, float]]:
    values: dict[int, dict[int, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    for tag in TAGS:
        for year in YEARS:
            for row in json.loads((folder / f"{tag}_{year}.json").read_text())["data"]:
                values[row["cik"]][year][tag] = float(row["val"])
    margins: dict[int, dict[int, float]] = {}
    low, high = br.REVENUE_RANGE
    for cik, years in sorted(values.items()):
        if any(tag in row for row in years.values() for tag in br.EXCLUDED_IF_REPORTED):
            continue
        found = {
            year: round(r[1] / r[0], 5)
            for year, row in sorted(years.items())
            if (r := br.owner_earnings(row)) is not None and low <= r[0] <= high
        }
        if found:
            margins[cik] = found
    return margins


def summary(rows: list[Later]) -> str:
    def points(pick: Callable[[Later], float]) -> str:
        return f"{median(pick(r) for r in rows) * 100:.1f}"

    latest = points(lambda r: abs(r.later - r.latest))
    average = points(lambda r: abs(r.later - r.average))
    between = points(lambda r: abs(r.later - halfway(r.latest, r.average)))
    start = points(lambda r: r.latest - r.average)
    end = points(lambda r: r.later - r.average)
    return (
        f"{len(rows)} cases; typical miss: latest year {latest}, average {average}, "
        f"halfway {between}; gap at the start {start}, three years later {end}"
    )


def main(argv: list[str]) -> None:
    match argv:
        case ["build", folder, target]:
            text = json.dumps(build(Path(folder)), separators=(",", ":"))
            Path(target).write_bytes(gzip.compress(text.encode(), mtime=0))
        case ["report", source]:
            saved = json.loads(gzip.decompress(Path(source).read_bytes()))
            rows = persistence(
                {int(c): {int(y): m for y, m in years.items()} for c, years in saved.items()}
            )
            above = [r for r in rows if r.latest > r.average]
            below = [r for r in rows if r.latest <= r.average]
            groups = {"all": rows, "latest above average": above, "latest below average": below}
            for year in sorted({r.year for r in above}):
                groups[f"above average in {year}"] = [r for r in above if r.year == year]
            print(len({r.cik for r in rows}), "companies")
            for name, group in groups.items():
                if group:
                    print(f"{name}: {summary(group)}")
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
