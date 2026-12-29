"""Build the monthly selling and material prices by industry used by ADR-508.

Usage: PYTHONPATH=. uv run python scripts/producer_price_table.py OUT_CSV_GZ WP_DATA...

WP_DATA are the commodity files `wp.data.*` from https://download.bls.gov/pub/time.series/wp/.
"""

import argparse
import gzip
from collections.abc import Iterable
from pathlib import Path

import pandas as pd

FIRST_YEAR = 1958
# Ken French's industry, the commodity group closest to what it sells, and its main material.
INDUSTRIES: dict[str, tuple[str, str | None]] = {
    "Agric": ("01", "0652"),
    "Food": ("02", "01"),
    "Soda": ("0262", "025"),
    "Beer": ("0261", "012"),
    "Smoke": ("152", "01"),
    "Toys": ("151", "066"),
    "Hshld": ("12", "06"),
    "Clths": ("0381", "03"),
    "Drugs": ("063", "061"),
    "Chems": ("061", "057"),
    "Rubbr": ("07", "061"),
    "Txtls": ("03", "015"),
    "BldMt": ("13", "05"),
    "Steel": ("101", "1012"),
    "FabPr": ("107", "1017"),
    "Mach": ("114", "1017"),
    "ElcEq": ("117", "102"),
    "Autos": ("1411", "1017"),
    "Ships": ("144", "1017"),
    "Mines": ("1022", "05"),
    "Coal": ("051", None),
    "Oil": ("0561", None),
    "Util": ("054", "051"),
    "Chips": ("1178", "102"),
    "Paper": ("091", "0911"),
    "Boxes": ("0915", "0914"),
}


def build(paths: Iterable[Path]) -> pd.DataFrame:
    """Unadjusted monthly index values. Yearly changes need no seasonal adjustment."""
    wanted: dict[str, list[tuple[str, str]]] = {}
    for industry, codes in INDUSTRIES.items():
        for name, code in zip(("output", "input"), codes, strict=True):
            if code is not None:
                wanted.setdefault(f"WPU{code}", []).append((industry, name))
    rows = []
    for path in paths:
        with path.open(encoding="latin1") as lines:
            for line in lines:
                if line.split("\t", 1)[0].strip() not in wanted:
                    continue
                series, year, period, value, *_ = (cell.strip() for cell in line.split("\t"))
                if int(year) >= FIRST_YEAR and period != "M13" and value != "-":
                    rows += [
                        (f"{year}-{period[1:]}", industry, name, float(value))
                        for industry, name in wanted[series]
                    ]
    long = pd.DataFrame(rows, columns=["month", "industry", "name", "value"])
    return long.pivot(index=["month", "industry"], columns="name", values="value")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("data", type=Path, nargs="+")
    args = parser.parse_args(argv)
    text = build(args.data)[["output", "input"]].to_csv()
    args.out.write_bytes(gzip.compress(text.encode(), mtime=0))


if __name__ == "__main__":
    main()
