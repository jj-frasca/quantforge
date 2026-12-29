"""Run the look at notes around ten-year auctions once (ADR-548).

Usage: PYTHONPATH=. uv run python scripts/auction_notes.py check PRICES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/auction_notes.py run PRICES_CSV FACTOR_ZIP OUT_DIR

`check` counts days and prints no return. `run` refuses to run twice. The auction dates are in
docs/evidence/ADR-548. The price table stays outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.auction_notes import look, positions

AUCTIONS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-548/auctions.csv"

PRICES_SHA256 = "d9af51d1485eb468a7beae420fe12e8b38d8f368de680cae8d95d4c346cebfe5"
AUCTIONS_SHA256 = "271c4367785296e666ce5c59fe77a3e53e3407f6087528efecfd3ebc31a700e0"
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


def load_prices(path: Path) -> pd.Series:
    table = pd.read_csv(registered(path, PRICES_SHA256), parse_dates=["day"])
    return table.set_index("day")["level"]


def load_auctions() -> list[pd.Timestamp]:
    return list(pd.to_datetime(pd.read_csv(registered(AUCTIONS, AUCTIONS_SHA256))["day"]))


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
    auctions = load_auctions()
    if args.stage == "check":
        held = positions(pd.DatetimeIndex(prices.index), auctions)
        print(
            f"{len(auctions)} auctions, owed {(held < 0).mean():.0%}, held {(held > 0).mean():.0%} of days"
        )
        return
    result = look(market, bills, prices, auctions)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
