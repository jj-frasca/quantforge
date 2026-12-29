"""Build the yearly investment and plant by industry used by ADR-528.

Usage: PYTHONPATH=. uv run python scripts/investment_table.py OUT_CSV_GZ FIXED_ASSETS SERIES_REGISTER

The two inputs are FixedAssets.txt and SeriesRegister.txt from
https://apps.bea.gov/national/FixedAssets/Release/TXT/.
"""

import argparse
import csv
import gzip
from pathlib import Path

import pandas as pd

FIRST_YEAR = 1947
# What each column is: the start and end of its series codes, and the bureau's table.
TABLES = {
    "investment": ("i3n", "es00", "FAAt307ESI"),
    "research": ("i3n", "ip00", "FAAt307I"),
    "stock": ("kcn", "es00", "FAAt302ESI"),
}
# Ken French's industry and the bureau's industry closest to it by name.
INDUSTRIES = {
    "Agric": "11001",
    "Food": "31101",
    "Soda": "31201",
    "Beer": "31201",
    "Smoke": "31201",
    "Toys": "33901",
    "Fun": "71001",
    "Books": "32301",
    "Hshld": "33701",
    "Clths": "315a1",
    "Hlth": "62001",
    "MedEq": "33801",
    "Drugs": "32501",
    "Chems": "32501",
    "Rubbr": "32601",
    "Txtls": "313t1",
    "BldMt": "32701",
    "Cnstr": "23001",
    "Steel": "33101",
    "FabPr": "33201",
    "Mach": "33301",
    "ElcEq": "33501",
    "Autos": "336m1",
    "Aero": "336o1",
    "Ships": "336o1",
    "Guns": "336o1",
    "Gold": "21201",
    "Mines": "21201",
    "Coal": "21201",
    "Oil": "21101",
    "Util": "22001",
    "Telcm": "51301",
    "PerSv": "81001",
    "BusSv": "54121",
    "Hardw": "33401",
    "Softw": "51101",
    "Chips": "33401",
    "LabEq": "33401",
    "Paper": "32201",
    "Boxes": "32201",
    "Trans": "48001",
    "Whlsl": "42001",
    "Rtail": "44RT1",
    "Meals": "72001",
    "Banks": "52211",
    "Insur": "52401",
    "Fin": "52301",
}


def _in_register(path: Path) -> set[tuple[str, str]]:
    """Every series with each table that prints it."""
    with path.open(encoding="utf-8-sig", newline="") as lines:
        rows = list(csv.reader(lines))[1:]
    return {(row[0], ref.split(":")[0]) for row in rows for ref in row[5].split("|")}


def build(data: Path, register: Path) -> pd.DataFrame:
    wanted: dict[str, list[tuple[str, str]]] = {}
    for industry, code in INDUSTRIES.items():
        for name, (start, end, _) in TABLES.items():
            wanted.setdefault(f"{start}{code}{end}", []).append((industry, name))
    known = _in_register(register)
    for series, uses in wanted.items():
        if (series, TABLES[uses[0][1]][2]) not in known:
            raise ValueError(f"the register does not place {series} in its table")
    rows = []
    with data.open(encoding="utf-8-sig", newline="") as lines:
        for series, year, value in csv.reader(lines):
            if series in wanted and int(year) >= FIRST_YEAR:
                number = float(value.replace(",", ""))
                rows += [(int(year), industry, name, number) for industry, name in wanted[series]]
    long = pd.DataFrame(rows, columns=["year", "industry", "name", "value"])
    return long.pivot(index=["year", "industry"], columns="name", values="value")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("out", "data", "register"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    text = build(args.data, args.register)[list(TABLES)].to_csv()
    args.out.write_bytes(gzip.compress(text.encode(), mtime=0))


if __name__ == "__main__":
    main()
