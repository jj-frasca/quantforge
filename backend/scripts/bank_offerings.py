"""Run the look at savings banks' share offerings once (ADR-577).

Usage: PYTHONPATH=. uv run python scripts/bank_offerings.py check
       PYTHONPATH=. uv run python scripts/bank_offerings.py run DAILY_ZIP OUT_DIR

`check` counts offerings and prints no gain. `run` refuses to run twice. DAILY_ZIP is Kenneth
French's file of daily factors. The offerings are in docs/evidence/ADR-577.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bank_offerings import look

OFFERINGS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-577/offerings.csv"
OFFERINGS_SHA256 = "3cd37ab943c7ba2bf7bf79651f095392d6a0aee8b4e0c24e1cfd3cdff9c23a81"
DAILY_SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"
START, END = "2007-01", "2026-10"


def _registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_market(path: Path) -> pd.Series:
    """Daily total returns of US shares."""
    with zipfile.ZipFile(_registered(path, DAILY_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    excess, bills = header.index("Mkt-RF"), header.index("RF")
    kept = [row for row in rows if len(row[0]) == 8 and row[0].isdigit()]
    returns = [(float(row[excess]) + float(row[bills])) / 100.0 for row in kept]
    return pd.Series(returns, index=pd.DatetimeIndex([row[0] for row in kept]))


def load_offerings() -> pd.DataFrame:
    path = _registered(OFFERINGS, OFFERINGS_SHA256)
    return pd.read_csv(path, parse_dates=["first_day", "close_day"])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    stages.add_parser("check")
    added = stages.add_parser("run")
    added.add_argument("daily", type=Path)
    added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "check":
        table = load_offerings()
        table["year"] = table["first_day"].dt.year
        print(pd.crosstab(table["year"], table["outcome"]).to_string())
        is_open = table["outcome"] == "open"
        print(f"{is_open.sum()} open, {(is_open & table['close'].notna()).sum()} with a close")
        return
    if (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    result = look(load_offerings(), load_market(args.daily), START, END)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
