"""Run the look at fuels with low and high stocks once (ADR-555).

Usage: PYTHONPATH=. uv run python scripts/scarce_fuels.py check FUNDS_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/scarce_fuels.py run FUNDS_CSV FACTOR_ZIP OUT_DIR

`check` counts positions and prints no return. `run` refuses to run twice. The stocks are in
docs/evidence/ADR-555; the fund returns stay outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.scarce_fuels import START, gaps_from_usual, look

STOCKS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-555/stocks.csv"

STOCKS_SHA256 = "87333ed1600854bc23061c0e6c8e1b4dabc7b9576442febc73bb2b9f19ee4152"
FUNDS_SHA256 = "eb36b1138e7e0c85806c51cbf0655d82895fb8a263082447d4f570cc29c3ff18"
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


def load_stocks(path: Path = STOCKS) -> dict[str, pd.Series]:
    table = pd.read_csv(registered(path, STOCKS_SHA256), parse_dates=["day"])
    found = {str(name): part.set_index("day")["stock"] for name, part in table.groupby("series")}
    found["gas_monthly"].index = pd.DatetimeIndex(found["gas_monthly"].index).to_period("M")
    return found


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("funds", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (market, bills), stocks = load_months(args.factors), load_stocks()
    funds = pd.read_csv(registered(args.funds, FUNDS_SHA256))
    funds = funds.set_index(pd.PeriodIndex(funds.pop("month"), freq="M"))
    if args.stage == "check":
        known = gaps_from_usual(stocks, pd.period_range(START - 1, END - 1, freq="M"))
        for fuel, gap in known.items():
            turns = int(((gap < 0).astype(int).diff().iloc[1:] != 0).sum())
            print(f"{fuel}: {len(gap)} months, held in {(gap < 0).mean():.0%}, {turns} changes")
        return
    result = look(market, bills, stocks, funds)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
