"""Run the look at Treasury notes on top of shares once (ADR-535).

Usage: PYTHONPATH=. uv run python scripts/bonds_on_top.py check FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/bonds_on_top.py run FACTOR_ZIP OUT_DIR

`check` prints how often notes are held, and no return. `run` refuses to run twice.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END, START, look, shares

YIELDS = Path(__file__).parents[2] / "docs/evidence/ADR-535/yields.csv"
YIELDS_SHA256 = "da06ad6098541751adbab1ec5db72e2bd72c77052d79b73180455d402e3e920a"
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


def load_yields() -> pd.DataFrame:
    table = pd.read_csv(registered(YIELDS, YIELDS_SHA256), index_col="month")
    table.index = pd.PeriodIndex(table.index, freq="M")
    return table


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (market, bills), yields = load_months(args.factors), load_yields()
    if args.stage == "check":
        held = shares(yields, bills).loc[START - 1 : END - 1]
        for idea, notes in held.items():
            print(
                f"{idea}: notes held in {int(notes.sum())} of {len(notes)} months, "
                f"{int((notes.diff().dropna() != 0).sum())} changes, "
                f"{int(notes.isna().sum())} missing"
            )
        return
    result = look(market, bills, yields)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
