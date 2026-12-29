"""One local ADR-518 attempt. Run from backend with PYTHONPATH=. and a directory of pinned ZIPs."""

import argparse
import csv
import hashlib
import json
from io import BytesIO, TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

from app.research.lab.rate_sensitivity import evaluate

INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
INDUSTRIES = "49_Industry_Portfolios_CSV.zip"
FACTORS = "F-F_Research_Data_Factors_CSV.zip"
RECEIPT = Path(__file__).resolve().parents[2] / "docs/evidence/FINDING-446/result.json"


def monthly(path: Path, pin: str, *, industries: bool) -> pd.DataFrame:
    """Read the specified monthly section only. Never scan the valuation tables."""
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("source digest mismatch")
    with ZipFile(BytesIO(raw)) as archive:
        (name,) = archive.namelist()
        with archive.open(name) as binary:
            lines = TextIOWrapper(binary, encoding="latin-1")
            if industries:
                next(
                    line
                    for line in lines
                    if line.strip() == "Average Value Weighted Returns -- Monthly"
                )
            reader = csv.reader(lines)
            header = next(
                row
                for row in reader
                if len(row) > 1
                and not row[0].strip()
                and (industries or row[1].strip() == "Mkt-RF")
            )
            columns = [c.strip() for c in header]
            selected = columns[1:] if industries else ["Mkt-RF", "RF"]
            indices = [columns.index(c) for c in selected]
            rows = []
            dates = []
            for row in reader:
                if not row or not any(cell.strip() for cell in row):
                    continue
                date = row[0].strip()
                if len(date) != 6 or not date.isdigit():
                    break
                if "196910" <= date <= "202610":
                    dates.append(date)
                    rows.append([float(row[i]) for i in indices])
                if date == "202610":
                    break
    values = pd.DataFrame(rows, index=pd.PeriodIndex(dates, freq="M"), columns=selected)
    return values.replace([-99.99, -999.0], float("nan")) / 100


def once(folder: Path, receipt: Path) -> None:
    receipt.parent.mkdir(parents=True, exist_ok=True)
    with receipt.open("x") as handle:
        handle.write('{"status": "consumed"}\n')
    assets = monthly(folder / INDUSTRIES, INDUSTRY_SHA256, industries=True)
    factors = monthly(folder / FACTORS, FACTOR_SHA256, industries=False)
    result = evaluate(assets, factors)
    encoded = json.dumps(result, indent=2, allow_nan=False) + "\n"
    pending = receipt.with_suffix(".pending")
    pending.write_text(encoded)
    pending.replace(receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    once(parser.parse_args().folder, RECEIPT)
