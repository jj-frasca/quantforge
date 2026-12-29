"""Run the look at cash parked in cash takeovers once (ADR-580).

Usage: PYTHONPATH=. uv run python scripts/cash_deals.py check
       PYTHONPATH=. uv run python scripts/cash_deals.py run MONTHLY_ZIP OUT_DIR

`check` counts deals and prints no gain. `run` refuses to run twice. MONTHLY_ZIP is Kenneth
French's file of monthly factors. The tables are in docs/evidence/ADR-580.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.cash_deals import chosen, look

TABLES = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-580"
CHECKSUMS = {
    "deals.csv": "283f1de512d7d9544d28d4bf04fdabb721b99081bda56f8c4fd3ff7cacc66374",
    "prices.csv.gz": "ea055695bf22b7d477398a9fa5f7c722a891365da8763cff7202e6b7bffcbd3c",
}
MONTHLY_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
START, END = "2009-10", "2026-06"


def _registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    deals, prices = (_registered(TABLES / name, sha) for name, sha in CHECKSUMS.items())
    return (
        pd.read_csv(deals, parse_dates=["filed", "buy_day", "end_day"]),
        pd.read_csv(prices, parse_dates=["day"]),
    )


def load_market(path: Path) -> tuple[pd.Series, pd.Series]:
    """Monthly return of one-month bills, and of US shares over bills."""
    with zipfile.ZipFile(_registered(path, MONTHLY_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    kept = [row for row in rows if len(row[0]) == 6 and row[0].isdigit()]
    months = pd.PeriodIndex([f"{row[0][:4]}-{row[0][4:]}" for row in kept], freq="M")
    bills, shares = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in kept], index=months)
        for name in ("RF", "Mkt-RF")
    )
    return bills.loc["2009-07":END], shares.loc["2009-07":END]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    stages.add_parser("check")
    added = stages.add_parser("run")
    added.add_argument("monthly", type=Path)
    added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    deals, prices = load_tables()
    if args.stage == "check":
        bought = chosen(deals)
        print(f"{len(deals)} deals with a price, {len(bought)} bought")
        print(bought.groupby(bought["buy_day"].dt.year).size().to_dict())
        return
    bills, shares = load_market(args.monthly)
    result = look(deals, prices, bills, shares, START, END)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
