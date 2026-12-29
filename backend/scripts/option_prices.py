"""Run the look at ideas from option prices once (ADR-541).

Usage: PYTHONPATH=. uv run python scripts/option_prices.py check PRICES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/option_prices.py run PRICES_CSV FACTOR_ZIP OUT_DIR

`check` compares the put index with its published yearly returns, and prints no idea's return. `run`
refuses to run twice. ADR-541 says how the price table was made; it stays outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.option_prices import START, dear, look

PRICES_SHA256 = "88fddbd8e2eeeba2ba482b4f11f4895b6df67e98d7d16d0008b767179e39aaf0"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

# Yearly returns of the put index in percent from 2011, from its fact sheet of November 2026.
PUBLISHED = (6.2, 8.1, 12.3, 6.4, 6.4, 7.8, 10.8, -5.9, 13.5, 2.1, 21.8, -7.7, 14.3, 17.8, 9.2)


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
        returns = prices["put_level"].pct_change(fill_method=None)
        gaps = [
            100.0 * ((1.0 + returns.loc[f"{year}-01" : f"{year}-12"]).prod() - 1.0) - value
            for year, value in enumerate(PUBLISHED, start=2011)
        ]
        print("put index: points from the fact sheet:", *(f"{gap:+.2f}" for gap in gaps))
        held = dear(prices).loc[START - 1 :]
        print(
            f"dear in {held.mean():.0%} of months, {int((held.diff().abs() > 0.0).sum())} changes"
        )
        return
    result = look(market, bills, prices)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
