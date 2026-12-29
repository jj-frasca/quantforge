"""Run the look at closed-end funds below the value they own once (ADR-549).

Usage: PYTHONPATH=. uv run python scripts/fund_discounts.py check FUNDS_CSV HEDGES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/fund_discounts.py run FUNDS_CSV HEDGES_CSV FACTOR_ZIP OUT

`check` counts funds and prints no return. `run` refuses to run twice. ADR-549 says how the tables
were made; they stay outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.fund_discounts import LEAST_DOLLARS, START, FundPanel, exposures, look

FUNDS_SHA256 = "dbff041e9a7771b363f1a3a1cad9a71c4a16e8cfde411d173282de0493560e44"
HEDGES_SHA256 = "50d9db9f2a0a8e45ff74c52796caf623fe5138e985155cdbc8f9167686fc9457"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_months(path: Path) -> tuple[pd.Series, pd.Series]:
    """Monthly total returns of the market and of bills."""
    with zipfile.ZipFile(registered(path, FACTORS_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    kept = [row for row in rows if len(row[0]) == 6 and row[0].isdigit()]
    index = pd.PeriodIndex([f"{row[0][:4]}-{row[0][4:]}" for row in kept], freq="M")
    excess, bills = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in kept], index=index)
        for name in ("Mkt-RF", "RF")
    )
    return excess + bills, bills


def load_table(path: Path, checksum: str, column: str) -> pd.DataFrame:
    table = pd.read_csv(registered(path, checksum))
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return table.pivot(index="month", columns="fund", values=column)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        for name in ("funds", "hedges", "factors"):
            added.add_argument(name, type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    market, bills = load_months(args.factors)
    panel = FundPanel(*(load_table(args.funds, FUNDS_SHA256, name) for name in FundPanel._fields))
    hedges = load_table(args.hedges, HEDGES_SHA256, "price_return")
    if args.stage == "check":
        found = exposures(panel, hedges, bills)
        for month in pd.period_range(START - 1, END, freq="M")[::36]:
            traded = panel.daily_dollars.loc[month] >= LEAST_DOLLARS
            known = traded & traded.index.isin(found.betas[month].columns)
            both = known & found.is_share_fund.loc[month].astype(bool)
            print(f"{month}: {int(known.sum())} funds, {int(both.sum())} of them share funds")
        lost = panel.discount.loc[START - 1 : END - 1].notna().to_numpy() & (
            panel.price_return.loc[START:END].isna().to_numpy()
        )
        print(f"{int(lost.sum())} months in which a fund has a discount but no next return")
        return
    result = look(market, bills, panel, hedges)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
