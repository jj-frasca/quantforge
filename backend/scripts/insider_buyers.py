"""Count companies whose insiders bought shares, by month and industry (ADR-505).

Usage: PYTHONPATH=. uv run python scripts/insider_buyers.py ZIP_DIR SIC_CSV SIC_DEFINITIONS_ZIP OUT_CSV_GZ

ZIP_DIR holds the SEC's quarterly insider transaction data sets as YEARqQUARTER_form345.zip.
"""

import argparse
import csv
import gzip
import zipfile
from collections.abc import Iterator
from io import TextIOWrapper
from multiprocessing import Pool
from pathlib import Path

import pandas as pd

from app.research.lab.filing_months import decision_month, industry_of

WINDOW = 6
Purchase = tuple[int, str]


def _rows(archive: zipfile.ZipFile, name: str) -> Iterator[dict[str, str]]:
    with archive.open(name) as raw:
        text = TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
        yield from csv.DictReader(text, delimiter="\t", quoting=csv.QUOTE_NONE)


def purchases(path: Path) -> set[Purchase]:
    """Company and filing date of each Form 4 with a market purchase by an officer or director."""
    with zipfile.ZipFile(path) as archive:
        filings = {
            row["ACCESSION_NUMBER"]: (int(row["ISSUERCIK"]), row["FILING_DATE"])
            for row in _rows(archive, "SUBMISSION.tsv")
            if row["DOCUMENT_TYPE"] == "4"
        }
        managers = {
            row["ACCESSION_NUMBER"]
            for row in _rows(archive, "REPORTINGOWNER.tsv")
            if any(role in row["RPTOWNER_RELATIONSHIP"] for role in ("Officer", "Director"))
        }
        bought = {
            row["ACCESSION_NUMBER"]
            for row in _rows(archive, "NONDERIV_TRANS.tsv")
            if row["TRANS_CODE"] == "P"
            and row["TRANS_ACQUIRED_DISP_CD"] == "A"
            and float(row["TRANS_PRICEPERSHARE"] or 0.0) > 0.0
        }
    return {filings[key] for key in bought & managers & filings.keys()}


def count(events: pd.DataFrame) -> pd.Series:
    """Companies with a purchase filed in the last six months, by month and industry."""
    months = decision_month(events["filed"])
    spread = pd.concat(
        [
            events.assign(month=months + ahead)[["month", "industry", "company"]]
            for ahead in range(WINDOW)
        ]
    ).drop_duplicates()
    span = pd.period_range(months.min() + WINDOW - 1, months.max(), freq="M")
    shape = pd.MultiIndex.from_product(
        [span, sorted(events["industry"].unique())], names=["month", "industry"]
    )
    counted = spread.groupby(["month", "industry"]).size()
    return counted.reindex(shape, fill_value=0).rename("buyers")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zips", "sic", "definitions", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    paths = sorted(args.zips.glob("*_form345.zip"))
    with Pool() as pool:
        found = set().union(*pool.map(purchases, paths))
    codes = pd.read_csv(args.sic, header=None, names=["company", "code"], index_col="company")
    with zipfile.ZipFile(args.definitions) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    industry = industry_of(codes["code"], text)
    events = pd.DataFrame(sorted(found), columns=["company", "filed"])
    events["filed"] = pd.to_datetime(events["filed"], format="%d-%b-%Y")
    events["industry"] = events["company"].map(industry)
    known = events.dropna(subset="industry")
    table = count(known).to_csv().encode()
    args.out.write_bytes(gzip.compress(table, mtime=0))
    print(f"{len(paths)} files, {len(events)} purchases by day, {len(known)} with an industry")


if __name__ == "__main__":
    main()
