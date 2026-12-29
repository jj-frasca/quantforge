"""Run the look at the weekly reports on who holds futures once (ADR-552).

Usage: PYTHONPATH=. uv run python scripts/futures_interest.py check POSITIONS_CSV FUNDS_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/futures_interest.py run POSITIONS_CSV FUNDS_CSV FACTOR_ZIP OUT

`check` counts months and prints no return. `run` refuses to run twice. The tables stay outside the
public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.futures_interest import START, WINDOW, YEAR, look, signals

POSITIONS_SHA256 = "2e95501303589c015dc7abf9e1bfcbaa162987e779247ffa70c6abe150cdbd46"
FUNDS_SHA256 = "790f5b156ec760c3710dcfa93c3616c3c7f7ed864468f6c1c7fd5b281ac4f5e7"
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


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        for name in ("positions", "funds", "factors"):
            added.add_argument(name, type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    market, bills = load_months(args.factors)
    positions = pd.read_csv(registered(args.positions, POSITIONS_SHA256), parse_dates=["day"])
    funds = pd.read_csv(registered(args.funds, FUNDS_SHA256))
    funds = funds.set_index(pd.PeriodIndex(funds.pop("month"), freq="M"))
    if args.stage == "check":
        months = pd.period_range(START - 1 - YEAR - WINDOW, END - 1, freq="M")
        chosen = signals(positions, months).loc[START - 1 :]
        for idea, part in chosen.items():
            turns = int((part.diff().iloc[1:] != 0.0).sum())
            print(f"{idea}: {len(part)} months, held in {part.mean():.0%}, {turns} changes")
        return
    result = look(market, bills, positions, funds)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
