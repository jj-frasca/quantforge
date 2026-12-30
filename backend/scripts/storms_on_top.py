"""Run the look at a catastrophe bond fund on top of US shares once (ADR-584).

Usage: PYTHONPATH=. uv run python scripts/storms_on_top.py check PRICES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/storms_on_top.py run PRICES_CSV FACTOR_ZIP OUT_DIR

`check` compares the fund with its filed averages, and prints no other return. `run` refuses to run
twice. ADR-584 says how the price table was made; it stays outside the public
repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.storms_on_top import FUND, look

PRICES_SHA256 = "c64005009da39b81d49988e28fd618eaa262d8be5c1750e0471b14609bd5cc44"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

# Average yearly returns in percent to December, from the fund's prospectuses: (years, end year).
FILED = {
    (5, 2020): 3.49,
    (5, 2025): 9.47,
    (10, 2025): 6.44,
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


def load_fund(path: Path) -> pd.Series:
    table = pd.read_csv(registered(path, PRICES_SHA256))
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return table.set_index("month")[FUND]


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
    (market, bills), fund = load_months(args.factors), load_fund(args.prices)
    if args.stage == "check":
        for (years, year), filed in FILED.items():
            grown = fund.loc[f"{year}-12"] / fund.loc[f"{year - years}-12"]
            gap = 100.0 * (grown ** (1.0 / years) - 1.0) - filed
            print(f"{years} years to {year}: {gap:+.2f} points a year from the filing")
        return
    result = look(market, bills, fund)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
