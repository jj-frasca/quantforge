"""Run the look at gold on top of US shares once (ADR-545).

Usage: PYTHONPATH=. uv run python scripts/gold_on_top.py check GOLD_CSV PRICES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/gold_on_top.py run GOLD_CSV PRICES_CSV FACTOR_ZIP OUT_DIR

`check` counts how often each idea holds gold, and prints no return. `run` refuses to run twice.
ADR-545 says how the tables were made; the gold table stays outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.gold_on_top import choices, look, months_tested

GOLD_SHA256 = "d177ca631be0755b12bc6ea6cc69663d5a4524de916e7432bc4dbb75357d27dd"
PRICES_SHA256 = "d7c55f36e19542c4ca8134710770e1746f8e084f7f5f2ae9613830ab6b4d82fe"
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


def load_table(path: Path, checksum: str) -> pd.DataFrame:
    table = pd.read_csv(registered(path, checksum))
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return table.set_index("month")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("gold", type=Path)
        added.add_argument("prices", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    market, bills = load_months(args.factors)
    gold = load_table(args.gold, GOLD_SHA256)
    prices = load_table(args.prices, PRICES_SHA256)["index"]
    if args.stage == "check":
        held = choices(bills, gold, prices).loc[months_tested()]
        print(f"{len(held)} months, {int(held.isna().sum().sum())} without a choice")
        for idea, part in held.items():
            changes = int((part.diff().iloc[1:] != 0.0).sum())
            print(f"{idea}: holds gold in {(part > 0.0).mean():.0%} of months, {changes} changes")
        return
    result = look(market, bills, gold, prices)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
