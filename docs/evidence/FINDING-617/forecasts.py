"""How close does Academy's December forecast come? (FINDING-617, rule.md)

python3 -I forecasts.py forecasts.csv
"""

import csv
import sys
from statistics import median

NOW = 215.9  # nine months to October 2026, $M
FORECAST = (370.0 + 390.0) / 2  # release of 2026-12-08
REFUNDS = 84.0  # on the page: tariff refunds inside the nine months
MARK = 260.0  # on the page: below this, without refunds, the case is broken


def miss(row: dict[str, str], name: str) -> str:
    if not row[f"{name}_low"]:
        return "no range"
    centre = (float(row[f"{name}_low"]) + float(row[f"{name}_high"])) / 2
    return f"{float(row[name]) / centre - 1:+.1%}"


def main(path: str) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    holiday, gaps = [], []
    for row in rows:
        cash, before = float(row["cash"]), float(row["nine_months"])
        holiday.append(cash - before)
        text = ""
        if row["cash_low"]:
            centre = (float(row["cash_low"]) + float(row["cash_high"])) / 2
            gaps.append(cash - centre)
            text = f" implied {centre - before:.0f}, year {gaps[-1]:+.0f}"
        print(
            f"{row['year']} sales {miss(row, 'sales')}, per share {miss(row, 'eps')}, "
            f"cash {miss(row, 'cash')}, holiday quarter {holiday[-1]:.0f}{text}"
        )
    needed = FORECAST - NOW
    print(f"median cash miss {median(gaps):+.0f}: year {FORECAST + median(gaps):.0f}")
    print(
        f"holiday quarter needed {needed:.0f}; reached in "
        f"{sum(h >= needed for h in holiday)} of {len(holiday)}; "
        f"median {median(holiday):.0f} gives year {NOW + median(holiday):.0f}"
    )
    edge = MARK + REFUNDS - NOW
    print(
        f"mark broken below {edge:.0f}: {sum(h < edge for h in holiday)} "
        f"of {len(holiday)} holiday quarters"
    )


if __name__ == "__main__":
    main(sys.argv[1])
