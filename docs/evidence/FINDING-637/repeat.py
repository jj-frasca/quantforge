"""The bear case if sales and margin repeated 2007 to 2010 (FINDING-637).

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-637/repeat.py

Every other input of the bear case, the exit multiple included, stays as published.
"""

import csv
import json
from pathlib import Path

from app.research.equity.scenario import DossierInputs, evaluate

HERE = Path(__file__).resolve().parent
EQUITY = HERE.parents[1] / "equity"

with (HERE / "slump.csv").open() as handle:
    rows = {row["symbol"]: row for row in csv.DictReader(handle)}
for symbol in ("CROX", "GGG", "LEVI", "OMCL"):
    row = rows[symbol]
    sales = float(row["sales_2010"]) / float(row["sales_2007"])
    profit = float(row["profit_2010"]) / float(row["profit_2007"])
    raw = json.loads((EQUITY / f"{symbol}-2026-12-23" / "inputs.json").read_text())
    published = evaluate(DossierInputs.model_validate(raw))["bear"].annual_return
    raw["cases"]["bear"]["revenue_growth"] = sales ** (1 / 3) - 1
    raw["cases"]["bear"]["final_margin"] = raw["current_margin"] * profit / sales
    repeated = evaluate(DossierInputs.model_validate(raw))["bear"].annual_return
    print(
        f"{symbol}: bear case {100 * published:.1f} % a year, repeated {100 * repeated:.1f} %"
    )
