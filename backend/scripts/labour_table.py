"""Build the monthly jobs, hours and wages by industry used by ADR-506.

Usage: PYTHONPATH=. uv run python scripts/labour_table.py CES_DATA OUT_CSV_GZ

CES_DATA is `ce.data.0.AllCESSeries` from https://download.bls.gov/pub/time.series/ce/.
"""

import argparse
import gzip
from pathlib import Path

import pandas as pd

TYPES = {"01": "jobs", "07": "hours", "08": "wages"}
# Ken French's industry and the Bureau of Labor Statistics industry closest to it.
INDUSTRIES = {
    "Food": "32311000",
    "Soda": "32329100",
    "Beer": "32329100",
    "Toys": "31339900",
    "Fun": "70713000",
    "Books": "50513100",
    "Hshld": "32325600",
    "Clths": "32315000",
    "Hlth": "65620001",
    "MedEq": "31339100",
    "Drugs": "32325400",
    "Chems": "32325100",
    "Rubbr": "32326000",
    "Txtls": "32313000",
    "BldMt": "31327000",
    "Cnstr": "20000000",
    "Steel": "31331000",
    "FabPr": "31332000",
    "Mach": "31333000",
    "ElcEq": "31335000",
    "Autos": "31336001",
    "Aero": "31336400",
    "Ships": "31336600",
    "Gold": "10212200",
    "Mines": "10212300",
    "Coal": "10212100",
    "Oil": "10211000",
    "Util": "44220000",
    "Telcm": "50517000",
    "PerSv": "80812000",
    "BusSv": "60561000",
    "Hardw": "31334100",
    "Softw": "50513200",
    "Chips": "31334400",
    "LabEq": "31334500",
    "Paper": "32322000",
    "Boxes": "31332400",
    "Trans": "43000000",
    "Whlsl": "41420000",
    "Rtail": "42000000",
    "Meals": "70722000",
    "Banks": "55522000",
    "Insur": "55524000",
    "RlEst": "55531000",
    "Fin": "55523000",
}


def build(path: Path) -> pd.DataFrame:
    """Unadjusted monthly values. Yearly changes need no seasonal adjustment."""
    shared: dict[str, list[tuple[str, str]]] = {}
    for industry, code in INDUSTRIES.items():
        for kind, name in TYPES.items():
            shared.setdefault(f"CEU{code}{kind}", []).append((industry, name))
    rows = []
    with path.open(encoding="latin1") as lines:
        for line in lines:
            if not line.startswith("CEU"):
                continue
            series, year, period, value, *_ = (cell.strip() for cell in line.split("\t"))
            if series in shared and int(year) >= 1990 and period != "M13" and value != "-":
                rows += [
                    (f"{year}-{period[1:]}", industry, name, float(value))
                    for industry, name in shared[series]
                ]
    long = pd.DataFrame(rows, columns=["month", "industry", "name", "value"])
    return long.pivot(index=["month", "industry"], columns="name", values="value")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    text = build(args.data)[list(TYPES.values())].to_csv()
    args.out.write_bytes(gzip.compress(text.encode(), mtime=0))


if __name__ == "__main__":
    main()
