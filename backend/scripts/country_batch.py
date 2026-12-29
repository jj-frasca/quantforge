"""Run the pre-registered country batch once (ADR-509).

Usage: PYTHONPATH=. uv run python scripts/country_batch.py JST_DTA OUT_DIR

JST_DTA is release 6 of the Jordà-Schularick-Taylor Macrohistory Database, in Stata format, from
https://www.macrohistory.net/database/ (CC BY-NC-SA 4.0). It stays local.
"""

import argparse
import hashlib
from pathlib import Path

import pandas as pd

from app.research.lab.country_batch import run_once

SHA256 = "b0ebb74a8d1b5b1bc9033fc46a6dcc578736afff8ce1e1086b7840f2649e79b3"
COLUMNS = {
    "total": "eq_tr",
    "dividend": "eq_div_rtn",
    "dividend_yield": "eq_dp",
    "currency": "xrusd",
    "loans": "tloans",
    "output": "gdp",
    "investment": "iy",
}


def tables(path: Path) -> dict[str, pd.DataFrame]:
    """One table for each field, for the countries with share returns."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise SystemExit(f"{path} is not the registered file")
    return arrange(pd.read_stata(path, convert_categoricals=False))


def arrange(rows: pd.DataFrame) -> dict[str, pd.DataFrame]:
    rows = rows.assign(year=rows["year"].astype(int))
    listed = rows.loc[rows["eq_tr"].notna(), "country"].unique()
    rows = rows[rows["country"].isin(listed)]
    return {
        name: rows.pivot(index="year", columns="country", values=column).astype(float)
        for name, column in COLUMNS.items()
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    target = args.out / "result.json"
    if target.exists():
        raise SystemExit(f"{target} exists; this batch runs once")
    result = run_once(tables(args.data))
    args.out.mkdir(parents=True, exist_ok=True)
    target.write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
