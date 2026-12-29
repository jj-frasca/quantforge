"""Run the look at pay taxes (ADR-560) or at visits for flu (ADR-561) and US shares once.

Usage: PYTHONPATH=. uv run python scripts/pay_and_flu.py check IDEA DAILY_ZIP
       PYTHONPATH=. uv run python scripts/pay_and_flu.py run IDEA DAILY_ZIP OUT_DIR

IDEA is growing_pay or little_flu. `check` counts days and prints no return. `run` refuses to run
twice. DAILY_ZIP is Kenneth French's file of daily factors.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.moods_and_votes import days_tested
from app.research.lab.pay_and_flu import STARTS, growing_pay, little_flu, look, positions

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence"
TAXES_SHA256 = "9d5f547918e3989e6fd33b535bb7f2e9436c9823c03263d6a967a8ad717e4948"
FLU_SHA256 = "a075c6b148c355b5844519ca1586a49d300849cbd6b8091130fb8eb07254199a"
DAILY_SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"


def registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_days(path: Path) -> tuple[pd.Series, pd.Series]:
    """Daily total returns of the market and of bills."""
    with zipfile.ZipFile(registered(path, DAILY_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    kept = [row for row in rows if len(row[0]) == 8 and row[0].isdigit()]
    index = pd.DatetimeIndex([row[0] for row in kept])
    excess, bills = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in kept], index=index)
        for name in ("Mkt-RF", "RF")
    )
    return excess + bills, bills


def load_series(path: Path, checksum: str) -> pd.Series:
    table = pd.read_csv(registered(path, checksum), index_col=0, parse_dates=True)
    return table.iloc[:, 0].astype(float)


def load_signal(idea: str) -> pd.Series:
    if idea == "growing_pay":
        return growing_pay(load_series(EVIDENCE / "ADR-560/withheld.csv", TAXES_SHA256))
    return little_flu(load_series(EVIDENCE / "ADR-561/flu.csv", FLU_SHA256))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("idea", choices=sorted(STARTS))
        added.add_argument("daily", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (market, bills), good = load_days(args.daily), load_signal(args.idea)
    if args.stage == "check":
        part = positions(days_tested(market, STARTS[args.idea]), good)
        turns = int((part.diff().iloc[1:] != 0.0).sum())
        print(f"{args.idea}: {len(part)} days, 1.5 on {(part > 1.0).mean():.0%}, {turns} changes")
        return
    result = look(args.idea, market, bills, good)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
