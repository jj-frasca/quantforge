"""Build the sales between industry groups used by ADR-510, or by ADR-511 with --early.

With --final it builds each group's sales to governments and abroad instead, for ADR-532.

Usage: PYTHONPATH=. uv run python scripts/linked_table.py OUT_CSV_GZ FOLDER [--early | --final]

FOLDER holds the unpacked tables from https://www.bea.gov/industry/historical-benchmark-input-output-tables
under the names below. Each is the use table: sales of a commodity (row) to an industry (column).
"""

import argparse
import gzip
from collections.abc import Iterator, Mapping
from pathlib import Path

import pandas as pd

from app.research.lab.linked_industries import GROUPS

SOURCES = {
    1967: "1967 Transactions 85-level Data.txt",
    1972: "1972 Transactions 85-level Data.txt",
    1977: "1977 Transactions 85-level Data.txt",
    1982: "82-2dall.txt",
    1987: "TBL2-87.DAT",
    1992: "IOUSE.TXT",
}
EARLY_SOURCES = {
    1947: "1947 Transactions 85-level Data.txt",
    1958: "1958 Transactions 85-level Data.txt",
    1963: "1963 Transactions 85-level Data.txt",
}
# In the two oldest tables this code meant research, not restaurants.
OLD_RESEARCH = {(1947, "74"), (1958, "74")}
# The bureau's two-digit industries, matched to Ken French's by name. A letter marks a part.
CODES: dict[str, str] = {
    "Agric": "1 2 3 4",
    "Mines": "5 6 9 10",
    "Coal": "7",
    "Oil": "8 31",
    "Cnstr": "11 12",
    "Guns": "13",
    "Food": "14",
    "Smoke": "15",
    "Txtls": "16 17 19",
    "Clths": "18 33 34",
    "BldMt": "20 21 35 36 40 42",
    "Hshld": "22 23 29B 54 63",
    "Paper": "24",
    "Boxes": "25 39",
    "Books": "26",
    "Chems": "27 28 30",
    "Drugs": "29 29A",
    "Rubbr": "32",
    "Steel": "37 38",
    "FabPr": "41",
    "Mach": "43 44 45 46 47 48 49 50 52",
    "Hardw": "51",
    "ElcEq": "53 55 58",
    "Chips": "56 57",
    "Autos": "59",
    "Aero": "60",
    "Ships": "61",
    "LabEq": "62",
    "Toys": "64",
    "Trans": "65",
    "Telcm": "66 67",
    "Util": "68",
    "Trade": "69",
    "Money": "70",
    "RlEst": "71",
    "PerSv": "72 75",
    "BusSv": "73",
    "Meals": "74",
    "Fun": "76",
    "Hlth": "77",
}
GROUP_OF = {code: group for group, codes in CODES.items() for code in codes.split()}


def group_of(code: str) -> str | None:
    """`05`, `5+6`, `29B` and `65A` all find their group. Final buyers have none."""
    first = code.strip().split("+")[0].lstrip("0")
    return GROUP_OF.get(first) or GROUP_OF.get(first.rstrip("ABCDE"))


def cells(year: int, line: str) -> tuple[str, str, float]:
    """Seller, buyer and value in millions of dollars."""
    if year == 1982:
        return line[:2], line[2:4], float(line[4:14].strip() or 0) / 10.0
    if year == 1987:
        return line[:5], line[6:11], float(line[16:25])
    if year == 1992:
        seller, buyer, _, value, *_ = line.split(",")
        return seller, buyer, float(value)
    seller, buyer, value, *_ = line.split()
    return seller, buyer, float(value) / (1000.0 if year in EARLY_SOURCES else 1.0)


def sales(year: int, text: str) -> Iterator[tuple[int, str, str, float]]:
    for line in text.splitlines():
        if line.strip():
            seller, buyer, value = cells(year, line)
            if {(year, seller), (year, buyer)} & OLD_RESEARCH:
                continue
            pair = group_of(seller), group_of(buyer)
            if pair[0] and pair[1] and pair[0] != pair[1] and value > 0.0:
                yield year, pair[0], pair[1], value


def build(folder: Path, sources: Mapping[int, str] = SOURCES) -> pd.DataFrame:
    rows = [
        row
        for year, name in sources.items()
        for row in sales(year, (folder / name).read_text(encoding="latin1"))
    ]
    table = pd.DataFrame(rows, columns=["table", "seller", "buyer", "value"])
    if not set(table["seller"]) | set(table["buyer"]) <= set(GROUPS):
        raise ValueError("a group has no industry")
    summed = table.groupby(["table", "seller", "buyer"], as_index=False)["value"].sum()
    rounded = summed.round({"value": 1})
    return rounded[rounded["value"] > 0.0]


def final_buyers(year: int) -> dict[str, str]:
    """What the codes from 93 mean. Stocks and imports are not sales, so they are left out."""
    if year == 1967:
        # Exports are printed only after imports are taken off, so they count for the total alone.
        return {"93": "", "94": "", "95": "government", "96": "government", "98": "government"}
    states = dict.fromkeys(("96", "97", "98", "99"), "government")
    return {"93": "", "94": "abroad", "95": "", **states}


def final_sales(folder: Path) -> pd.DataFrame:
    """Each group's sales to governments, abroad and to everybody, in millions of dollars."""
    rows = []
    for year, name in SOURCES.items():
        meaning = final_buyers(year)
        for line in (folder / name).read_text(encoding="latin1").splitlines():
            if not line.strip():
                continue
            seller, buyer, value = cells(year, line)
            group, kind = group_of(seller), meaning.get(buyer.strip()[:2], "others")
            if group and kind and value > 0.0:
                rows.append((year, group, kind, value))
    table = pd.DataFrame(rows, columns=["table", "group", "kind", "value"])
    wide = table.pivot_table(
        index=["table", "group"], columns="kind", values="value", aggfunc="sum", fill_value=0.0
    )
    wide["total"] = wide.sum(axis=1)
    return wide[["government", "abroad", "total"]].round(1).reset_index()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("folder", type=Path)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--early", action="store_true")
    choice.add_argument("--final", action="store_true")
    args = parser.parse_args(argv)
    if args.final:
        table = final_sales(args.folder)
    else:
        table = build(args.folder, EARLY_SOURCES if args.early else SOURCES)
    text = table.to_csv(index=False)
    args.out.write_bytes(gzip.compress(text.encode(), mtime=0))


if __name__ == "__main__":
    main()
