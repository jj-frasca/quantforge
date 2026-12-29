"""Run the look at merger funds on top of US shares once (ADR-542).

Usage: PYTHONPATH=. uv run python scripts/deals_on_top.py check PRICES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/deals_on_top.py run PRICES_CSV FACTOR_ZIP OUT_DIR

`check` compares both funds with their filed 10-year averages, and prints no other return. `run`
refuses to run twice. ADR-542 says how the price table was made; it stays outside the public
repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.deals_on_top import look

PRICES_SHA256 = "9b5156657fb63208c51615fc3e95d5dd0f009bba22491b4496bb674f312020c0"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

# Average yearly returns in percent for 10 years to December, from the funds' prospectuses.
FILED = {
    ("MERFX", 2009): 4.66,
    ("MERFX", 2018): 3.38,
    ("GABCX", 2009): 4.98,
    ("GABCX", 2018): 3.09,
    ("GABCX", 2025): 3.57,
}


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
        for (fund, year), filed in FILED.items():
            level = prices[fund]
            grown = level.loc[f"{year}-12"] / level.loc[f"{year - 10}-12"]
            gap = 100.0 * (grown**0.1 - 1.0) - filed
            print(f"{fund}, 10 years to {year}: {gap:+.2f} points a year from the filing")
        return
    result = look(market, bills, prices)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
