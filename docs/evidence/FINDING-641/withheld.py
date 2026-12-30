"""Base return a year with foreign dividend tax taken off; run from backend/ with PYTHONPATH=."""

import json
from pathlib import Path

from app.research.equity.scenario import DossierInputs, evaluate

EQUITY = Path("../docs/equity")
# Dividend a year in dollars, tax kept abroad
CASES = (
    ("ITRN-2026-12-24", 2.00, 0.25),
    ("OTEX-2026-12-23", 1.12, 0.15),
    ("OTEX-2026-12-23", 1.12, 0.25),
    ("LOGI-2026-12-23", 1.68, 0.15),
    ("LOGI-2026-12-23", 1.68, 0.35),
    ("OEC-2026-12-24", 0.08, 0.15),
)

for page, dividend, rate in CASES:
    inputs = DossierInputs(**json.loads((EQUITY / page / "inputs.json").read_text()))
    base = evaluate(inputs)["base"]
    lost = dividend * rate
    left = base.value_per_share - lost * inputs.years
    after = (left / inputs.price) ** (1 / inputs.years) - 1
    print(
        f"{inputs.symbol:5} {rate:.0%} of ${dividend:.2f} = ${lost:.2f} a share a year; "
        f"base {base.annual_return:.1%} -> {after:.1%}"
    )
