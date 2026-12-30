"""FINDING-599: FINDING-437's rule again, with growth from companies that bought few others.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-599/paid_growth.py``
Prices are only those already on the pages. Its companies and its list of 36 are kept as they were.
"""

import json
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from scripts.business_forecast import DOCS, estimates  # noqa: E402

from app.research.equity.margin_history import halfway  # noqa: E402
from app.research.equity.scenario import DossierInputs  # noqa: E402
from app.research.equity.shortlist import MIN_BASE  # noqa: E402

RULE = runpy.run_path(str(HERE.parent / "FINDING-437" / "simple_rule.py"))


def main() -> None:
    bands = json.loads((HERE / "result.json").read_text())["little"]["bands"]
    frozen = estimates()
    table = pd.read_csv(
        HERE.parent / "FINDING-437" / "returns.csv", keep_default_na=False
    )
    table = table.set_index("symbol")
    for symbol, row in table.iterrows():
        folder = DOCS / "equity" / str(row["folder"])
        page = DossierInputs.model_validate_json((folder / "inputs.json").read_text())
        average = json.loads((folder / "margins.json").read_text())["five_year_average"]
        band = int(np.searchsorted(RULE["UPPER"], frozen.at[symbol, "trend"]))
        growth = bands[band]["later_median"]
        base = page.cases["base"]
        table.at[symbol, "no_deals_growth"] = RULE["base_return"](
            page, growth, base.final_margin
        )
        table.at[symbol, "no_deals_both"] = RULE["base_return"](
            page, growth, halfway(page.current_margin, average)
        )
    table.to_csv(HERE / "returns.csv", float_format="%.4f")
    names = [
        "page",
        "rule_growth",
        "no_deals_growth",
        "rule_margin",
        "rule_both",
        "no_deals_both",
    ]
    short = table[table["shortlisted"].astype(str) == "True"]
    for name, group in (("all", table), ("shortlist", short)):
        print(name, len(group), group[names].median().round(3).to_dict())
        print("  at 10 % or more:", (group[names] >= MIN_BASE).sum().to_dict())
    old = ["page", "rule_growth", "rule_margin", "rule_both"]
    steady = short[(short[old] >= MIN_BASE).all(axis=1)]
    still = steady[(steady[names] >= MIN_BASE).all(axis=1)]
    print("passed before:", sorted(steady.index))
    print("still pass:", sorted(still.index))
    print(steady.loc[steady.index.difference(still.index), names].to_string())


if __name__ == "__main__":
    main()
