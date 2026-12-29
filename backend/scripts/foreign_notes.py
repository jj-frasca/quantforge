"""Run the look at four other countries' notes once (ADR-537).

Usage: PYTHONPATH=. uv run python scripts/foreign_notes.py check YIELDS_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/foreign_notes.py run YIELDS_CSV FACTOR_ZIP OUT_DIR

`check` prints how often notes are held, and no return. `run` refuses to run twice. ADR-537 says
how the yield table was made; it stays outside the public repository.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.foreign_notes import COUNTRIES, START, country_gaps, look

YIELDS_SHA256 = "ea333fc7024663498dcb277f75e5d0e4535dc51651875e24340bb73c5b32b0ca"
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


def load_yields(path: Path) -> dict[str, pd.DataFrame]:
    table = pd.read_csv(registered(path, YIELDS_SHA256))
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return {
        name: table[table["country"] == name].set_index("month").drop(columns="country")
        for name in COUNTRIES
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("yields", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (market, bills), yields = load_months(args.factors), load_yields(args.yields)
    if args.stage == "check":
        for name, table in yields.items():
            held = country_gaps(table)["held"].loc[START:]
            print(
                f"{name}: from {held.index[0]}, notes held in {int(held.sum())} of {len(held)} "
                f"months, {int((held.diff().dropna() != 0).sum())} changes"
            )
        return
    result = look(market, bills, yields)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
