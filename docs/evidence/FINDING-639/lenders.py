"""Sallie Mae and mortgage insurers with the losses of 2007 to 2012 (FINDING-639).

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-639/lenders.py
"""

import json
from pathlib import Path

from app.research.equity.scenario import DossierInputs, evaluate

EQUITY = Path(__file__).resolve().parents[2] / "equity"

# SLM: write-offs on its better private loans, % of average loans in repayment.
TRADITIONAL = {2007: 1.2, 2008: 1.4, 2009: 3.6, 2010: 3.6, 2011: 2.8, 2012: 2.7}
LOANS, KEPT = 16043.0, 0.76  # loans in repayment, $M; share left after tax
extra = [TRADITIONAL[year] - TRADITIONAL[2007] for year in (2008, 2009, 2010)]
yearly = [LOANS * KEPT * points / 100 for points in extra]
print(
    "SLM extra write-offs after tax:",
    ", ".join(f"{cost:.0f}" for cost in yearly),
    f"in all {sum(yearly):.0f}",
)
raw = json.loads((EQUITY / "SLM-2026-12-24/inputs-credit.json").read_text())
published = evaluate(DossierInputs.model_validate(raw))
# The stress file already has $80M a year more by the third year, building up in thirds.
counted = 80 * KEPT * (1 + 2 + 3) / 3
for case in raw["cases"].values():
    if case["final_margin"] == 0.125:
        case["claims"] += sum(yearly) - counted
deep = evaluate(DossierInputs.model_validate(raw))
for name in raw["cases"]:
    print(
        f"{name}: {100 * published[name].annual_return:.1f} % a year, then {100 * deep[name].annual_return:.1f} %"
    )

# MGIC: losses incurred by year against the risk insured at the end of 2007, $M.
LOSSES = {
    2007: 2365.4,
    2008: 3071.5,
    2009: 3379.4,
    2010: 1607.5,
    2011: 1714.7,
    2012: 2067.3,
}
RISK = 55794.0
three = sum(LOSSES[year] for year in (2007, 2008, 2009))
print(
    f"MGIC lost {100 * three / RISK:.0f} % of insured risk in three years, {100 * sum(LOSSES.values()) / RISK:.0f} % in six"
)
print(f"National MI holds {100 * 3800 / 61600:.1f} % of its insured risk as capital")
