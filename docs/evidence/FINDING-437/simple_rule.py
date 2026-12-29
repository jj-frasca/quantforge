"""FINDING-437: each page's base return if history, not judgement, sets growth and margin.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-437/simple_rule.py``

Growth is what companies with the same filed growth went on to have (FINDING-436). The margin ends halfway
between the page's current margin and the five-year average (FINDING-416). Price, debt, claims and exit
multiple stay as published. Prices are only those already on the pages.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "backend"))
from scripts.business_forecast import DOCS, estimates  # noqa: E402

from app.research.equity.margin_history import halfway  # noqa: E402
from app.research.equity.scenario import DossierInputs, evaluate  # noqa: E402
from app.research.equity.shortlist import MIN_BASE, read_entries, shortlisted  # noqa: E402

UPPER = [-0.1, -0.05, 0.0, 0.03, 0.06, 0.1, 0.15, 0.25]


def base_return(page: DossierInputs, growth: float, margin: float) -> float:
    case = page.cases["base"].model_copy(
        update={"revenue_growth": growth, "final_margin": margin}
    )
    return evaluate(page.model_copy(update={"cases": {"base": case}}))[
        "base"
    ].annual_return


def main() -> None:
    bands = json.loads((HERE.parent / "FINDING-436/growth.json").read_text())["bands"]
    frozen = estimates()
    entries = read_entries(DOCS / "equity")
    listed = {entry.symbol for entry in shortlisted(entries)}
    rows = []
    for entry in entries:
        if entry.symbol not in frozen.index or np.isnan(
            frozen.at[entry.symbol, "trend"]
        ):
            continue
        folder = DOCS / "equity" / entry.folder
        average = json.loads((folder / "margins.json").read_text())["five_year_average"]
        if average is None:
            continue
        page = DossierInputs.model_validate_json((folder / "inputs.json").read_text())
        base = page.cases["base"]
        growth = bands[int(np.searchsorted(UPPER, frozen.at[entry.symbol, "trend"]))][
            "later_median"
        ]
        margin = halfway(page.current_margin, average)
        rows.append(
            {
                "symbol": entry.symbol,
                "folder": entry.folder,
                "shortlisted": entry.symbol in listed,
                "page": entry.base,
                "rule_growth": base_return(page, growth, base.final_margin),
                "rule_margin": base_return(page, base.revenue_growth, margin),
                "rule_both": base_return(page, growth, margin),
            }
        )
    table = pd.DataFrame(rows).set_index("symbol").sort_index()
    table.to_csv(HERE / "returns.csv", float_format="%.4f")
    returns = ["page", "rule_growth", "rule_margin", "rule_both"]
    for name, group in (("all", table), ("shortlist", table[table["shortlisted"]])):
        print(name, len(group), group[returns].median().round(3).to_dict())
        print("  at 10 % or more:", (group[returns] >= MIN_BASE).sum().to_dict())
    print(
        "rank correlation",
        table[returns].corr("spearman").round(2).loc["page"].to_dict(),
    )
    short = table[table["shortlisted"]]
    steady = short[(short[returns] >= MIN_BASE).all(axis=1)]
    print("pass every version:", sorted(steady.index))
    print(
        "only with both:",
        sorted(set(short.index[short["rule_both"] >= MIN_BASE]) - set(steady.index)),
    )
    print("missing from the check:", sorted(listed - set(table.index)))


if __name__ == "__main__":
    main()
