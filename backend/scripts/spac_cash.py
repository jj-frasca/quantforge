"""Run the look at cash parked in blank-cheque companies once (ADR-579).

Usage: PYTHONPATH=. uv run python scripts/spac_cash.py check
       PYTHONPATH=. uv run python scripts/spac_cash.py run MONTHLY_ZIP OUT_DIR

`check` counts companies and prints no gain. `run` refuses to run twice. MONTHLY_ZIP is Kenneth
French's file of monthly factors, for the bill rate. The tables are in docs/evidence/ADR-579.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.spac_cash import BROKEN, DISCOUNT, look

TABLES = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-579"
CHECKSUMS = {
    "prices.csv.gz": "f76b412f6399206f09a2b2bb3748406358941bece73cdbead9d0c69ae7ba3009",
    "values.csv": "7efe374ed793df690f18a48bdc820baf2d4f4797d96b554b9fbb599ed2a0ab20",
    "ends.csv": "05eff62ae86f3d0b87df4b85787b646d5397d2021ab3bd52ae39e164a3dad201",
}
MONTHLY_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
START, END = "2014-01", "2026-06"


def _registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    prices, values, ends = (_registered(TABLES / name, sha) for name, sha in CHECKSUMS.items())
    return (
        pd.read_csv(prices, parse_dates=["day"]),
        pd.read_csv(values, parse_dates=["quarter", "known"]),
        pd.read_csv(ends, parse_dates=["stop", "paid"]),
    )


def load_bills(path: Path) -> pd.Series:
    """Monthly return of one-month Treasury bills."""
    with zipfile.ZipFile(_registered(path, MONTHLY_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    column = next(row for row in rows if row[0] == "" and "RF" in row).index("RF")
    kept = [row for row in rows if len(row[0]) == 6 and row[0].isdigit()]
    months = pd.PeriodIndex([f"{row[0][:4]}-{row[0][4:]}" for row in kept], freq="M")
    return pd.Series([float(row[column]) / 100.0 for row in kept], index=months).loc["2010-01":END]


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
    prices, values, ends = load_tables()
    if args.stage == "check":
        print(ends["kind"].value_counts().to_dict())
        month = prices["day"].dt.to_period("M")
        seen = prices.groupby([month, "spac"]).size().groupby(level=0).size()
        print(seen.groupby(seen.index.year).mean().round(1).to_dict())
        print(f"bought at {DISCOUNT:.0%} to {BROKEN:.0%} below the trust value")
        return
    result = look(prices, values, ends, load_bills(args.monthly), START, END)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
