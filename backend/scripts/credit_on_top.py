"""Run the look at credit funds on top of US shares once (ADR-540).

Usage: PYTHONPATH=. uv run python scripts/credit_on_top.py check PRICES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/credit_on_top.py run PRICES_CSV FACTOR_ZIP OUT_DIR

`check` compares both funds with their own filed yearly returns, and prints no return. `run`
refuses to run twice. ADR-540 says how the price table was made; it stays outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.credit_on_top import fund_returns, look, weights

PRICES_SHA256 = "e04db802df9826036c4d93255c427edd0eee1f893d4d3910ca1d6ec7f6c79614"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

# Total returns in percent for years to January from 1987, from the filings of May 1996 and 2001.
FILED = {
    "junk": (
        *(20.12, 2.54, 11.41, -1.84, -3.21, 31.27, 14.68, 17.54, -2.52, 19.01),
        *(9.01, 13.14, 5.34, 0.17, 4.70),
    ),
    "mortgages": (
        *(12.19, 5.30, 5.80, 11.98, 12.85, 13.00, 10.40, 5.18, 0.36, 15.64),
        *(5.15, 9.86, 6.79, -0.89, 14.12),
    ),
}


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


def load_prices(path: Path) -> pd.DataFrame:
    table = pd.read_csv(registered(path, PRICES_SHA256))
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return table.set_index("month")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("prices", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (market, bills), prices = load_months(args.factors), load_prices(args.prices)
    if args.stage == "check":
        returns = fund_returns(prices)
        for name, filed in FILED.items():
            gaps = [
                100.0 * ((1.0 + returns.loc[f"{year - 1}-02" : f"{year}-01", name]).prod() - 1.0)
                - value
                for year, value in enumerate(filed, start=1987)
            ]
            print(f"{name}: points from the filings, by year:", *(f"{gap:+.2f}" for gap in gaps))
        chosen = weights(returns, bills)
        for idea, parts in chosen.items():
            held = parts.dropna()
            changes = int((held.diff().abs().sum(axis=1) > 0.0).sum())
            print(f"{idea}: {changes} changes, held {held.mean().round(2).to_dict()}")
        return
    result = look(market, bills, prices)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
