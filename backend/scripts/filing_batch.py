"""Run the pre-registered filing batch once (ADR-503).

Usage: PYTHONPATH=. uv run python scripts/filing_batch.py INDUSTRY_ZIP FACTOR_ZIP OUT_DIR

Fetches the S&P 500 total return index, which is not saved, and refuses to run twice.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.filing_batch import FilingPanel, build_filing_panel, run_once
from app.research.lab.industry_batch import build_panel
from app.research.lab.sp500 import fetch_total_return_closes, month_returns

COUNTS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-503/filing-counts.csv.gz"
SHA256 = "f406d8cef7e10fd95604e600421961a65968cac3149a89ba1b253134b61db848"

INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def load(industry_zip: Path, factor_zip: Path) -> FilingPanel:
    _check(COUNTS, SHA256)
    table = pd.read_csv(COUNTS)
    months = pd.PeriodIndex(table.pop("month"), freq="M", name="month")
    table.index = pd.MultiIndex.from_arrays([months, table.pop("industry")])
    industries = build_panel(
        _library_text(industry_zip, INDUSTRY_SHA256), _library_text(factor_zip, FACTOR_SHA256)
    )
    return build_filing_panel(industries, table)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("industry_zip", "factor_zip", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    target = args.out / "result.json"
    if target.exists():
        raise SystemExit(f"{target} exists; this batch runs once")
    panel = load(args.industry_zip, args.factor_zip)
    result = run_once(panel, month_returns(fetch_total_return_closes("1998-05-01")))
    args.out.mkdir(parents=True, exist_ok=True)
    target.write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
