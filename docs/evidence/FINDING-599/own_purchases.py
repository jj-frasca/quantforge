"""FINDING-599: what each page's company itself paid for other companies in 2021 to 2025.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-599/own_purchases.py DEALS``
DEALS is the folder that growth_without_deals.py fills. SEC filings only.
"""

import json
import runpy
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
EQUITY = HERE.parents[1] / "equity"
YEARS = range(2021, 2026)


def main(folder: Path) -> None:
    deals = runpy.run_path(str(HERE / "growth_without_deals.py"))["deals"]
    paid = pd.DataFrame({year: deals(folder, year) for year in YEARS}).fillna(0.0)
    table = pd.read_csv(HERE / "returns.csv", keep_default_na=False).set_index("symbol")
    rows = {}
    for symbol, page in table.iterrows():
        dossier = EQUITY / str(page["folder"])
        facts = json.loads((dossier / "facts.json").read_text())
        inputs = json.loads((dossier / "inputs.json").read_text())
        earned = inputs["revenue"] * inputs["current_margin"]
        cik = int(facts.get("cik", 0))
        a_year = paid.loc[cik].sum() / 1e6 / len(YEARS) if cik in paid.index else 0.0
        rows[symbol] = {
            "shortlisted": page["shortlisted"],
            "paid_a_year_musd": round(a_year, 1),
            "part_of_owner_earnings": round(a_year / earned, 3) if earned > 0 else None,
        }
    out = pd.DataFrame(rows).T
    out.index.name = "symbol"
    out.to_csv(HERE / "own_purchases.csv")
    short = out[out["shortlisted"].astype(str) == "True"]
    share = pd.to_numeric(short["part_of_owner_earnings"])
    print(short[share > 0.5].sort_values("part_of_owner_earnings", ascending=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
