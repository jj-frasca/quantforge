"""OneMain with the loan losses of 2008 to 2010 (FINDING-638).

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-638/deep.py

Personal loans of American General Finance, its predecessor, from the annual reports.
"""

import json
from pathlib import Path

from app.research.equity.scenario import DossierInputs, evaluate

WRITE_OFFS = {
    2005: 5.46,
    2006: 4.08,
    2007: 4.20,
    2008: 5.96,
    2009: 8.36,
    2010: 6.14,
    2011: 3.95,
    2012: 3.64,
}
POINT = 195.0  # one point of write-offs after tax for a year, $M, from the page
NET_INCOME = 767.0

rise = {
    year: rate - WRITE_OFFS[2007]
    for year, rate in WRITE_OFFS.items()
    if year in (2008, 2009, 2010)
}
for year, points in rise.items():
    print(
        f"{year}: {points:+.1f} points, profit at today's size {NET_INCOME - POINT * points:.0f}"
    )
lost = POINT * sum(rise.values())
print(
    f"three years cost {lost:.0f} after tax, against {3 * NET_INCOME:.0f} of profit at today's rate"
)

folder = Path(__file__).resolve().parents[2] / "equity/OMF-2026-12-24"
raw = json.loads((folder / "inputs-credit.json").read_text())
now, start = raw["current_margin"], raw["revenue"]
published = evaluate(DossierInputs.model_validate(raw))
for name, case in raw["cases"].items():
    if case["final_margin"] >= now * 0.8:
        continue
    growth, end = 1 + case["revenue_growth"], case["final_margin"]
    counted = sum(start * growth**n * (now - end) * n / 3 for n in (1, 2, 3))
    case["claims"] += lost - counted
    print(f"{name}: already counted {counted:.0f}, added {lost - counted:.0f}")
deep = evaluate(DossierInputs.model_validate(raw))
for name in raw["cases"]:
    print(
        f"{name}: {100 * published[name].annual_return:.1f} % a year, then {100 * deep[name].annual_return:.1f} %"
    )
