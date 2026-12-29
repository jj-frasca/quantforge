"""Run the look at futures on expected swings once (ADR-550).

Usage: PYTHONPATH=. uv run python scripts/volatility_basis.py check PRICES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/volatility_basis.py run PRICES_CSV FACTOR_ZIP OUT_DIR

`check` counts days and prints no return. `run` refuses to run twice. The price table stays
outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.volatility_basis import look, positions

PRICES_SHA256 = "d0573a8adbb88e58fd8520707378ef37c2829ae5c2907076348b0e689dcefe1c"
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


def load_prices(path: Path) -> pd.DataFrame:
    return pd.read_csv(registered(path, PRICES_SHA256), parse_dates=["day"], index_col="day")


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
        held = positions(prices).loc["2012":]
        turns = int((held["fund"].diff().iloc[1:] != 0.0).sum())
        print(
            f"{len(held)} days, fund owed on {(held['fund'] < 0).mean():.0%}, {turns} turns, "
            f"shares part {held['shares'].min():.2f} to {held['shares'].max():.2f}, "
            f"middle {held['shares'].median():.2f}"
        )
        return
    result = look(market, bills, prices)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
