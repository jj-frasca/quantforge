"""Run the look at spun-off companies once (ADR-575).

Usage: PYTHONPATH=. uv run python scripts/spin_offs.py check LEVELS
       PYTHONPATH=. uv run python scripts/spin_offs.py run LEVELS FACTORS_ZIP OUT_DIR

`check` counts companies and prints no return. `run` refuses to run twice. LEVELS holds the worth of
each company by month and stays outside the repository. FACTORS_ZIP is Kenneth French's monthly file.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.spin_offs import holdings, look

COMPANIES = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-575/companies.csv"
COMPANIES_SHA256 = "bf58aec32e17cde7fa6edd57a92378b65381feebf79deda819c7c5b4a90b0cda"
LEVELS_SHA256 = "2eec9f90b5fe11b561c7e3a170b93b8946c85f81b50ebb8f831fabe0d338f9ad"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_companies() -> pd.DataFrame:
    table = pd.read_csv(registered(COMPANIES, COMPANIES_SHA256), dtype={"cik": str})
    table["bought"] = pd.PeriodIndex(table["bought"], freq="M")
    return table


def load_levels(path: Path) -> pd.DataFrame:
    table = pd.read_csv(registered(path, LEVELS_SHA256))
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return table.pivot(index="month", columns="symbol", values="level").sort_index()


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
        added.add_argument("levels", type=Path)
        if stage == "run":
            added.add_argument("factors", type=Path)
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    companies, levels = load_companies(), load_levels(args.levels)
    if args.stage == "check":
        count = (holdings(companies, levels) > 0.0).sum(axis=1)
        by_year = count.groupby(count.index.year).mean().round(1)
        print(f"{len(companies)} companies; held {count.min()} to {count.max()}")
        print(", ".join(f"{year}: {held}" for year, held in by_year.items()))
        return
    market, bills = load_months(args.factors)
    result = look(companies, levels, market, bills)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
