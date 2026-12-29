"""Run the pre-registered output batch once (ADR-530).

Usage: PYTHONPATH=. uv run python scripts/output_batch.py INDUSTRY_ZIP FACTOR_ZIP OUT
"""

import argparse
import gzip
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.industry_batch import IndustryPanel, build_panel
from app.research.lab.output_batch import run_once

FOLDER = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-530"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
OUTPUT_SHA256 = "24cf073030c47e66cb63b073fd4387e319ff5f62c60ffbd06ac4eb8efb2fd176"
USE_SHA256 = "7bbd857514aa0a51c969fc1b5b8be8f9de0d582aa71c4a4da1d0d9f716bb11d6"
# French's industry, the Board's output series, and its capacity-use series.
PAIRS = {
    "Food": ("G311", "G311"),
    "Soda": ("N31211", "G312"),
    "Beer": ("N31212", "G312"),
    "Smoke": ("G3122", "G312"),
    "Toys": ("G339", "G339"),
    "Books": ("G5131P", "G323"),
    "Hshld": ("G3256", "G325"),
    "Clths": ("G315", "G315"),
    "MedEq": ("N3391", "G339"),
    "Drugs": ("G3254", "G325"),
    "Chems": ("G3251", "G325"),
    "Rubbr": ("G326", "G326"),
    "Txtls": ("G313A4", "G313"),
    "BldMt": ("G327", "G327"),
    "Steel": ("G3311A2", "G3311A2"),
    "FabPr": ("G332", "G332"),
    "Mach": ("G333", "G333"),
    "ElcEq": ("G335", "G335"),
    "Autos": ("G3361T3", "G3361T3"),
    "Aero": ("G336411T3", "G3364T9"),
    "Ships": ("G3366", "G3364T9"),
    "Gold": ("G21222", "G2122"),
    "Mines": ("G2122", "G2122"),
    "Coal": ("N2121", "N2121"),
    "Oil": ("G211", "G211"),
    "Util": ("G2211A2", "G2211A2"),
    "Hardw": ("G3341", "G3341"),
    "Chips": ("G3344", "G3344"),
    "LabEq": ("G3345", "G334"),
    "Paper": ("G322", "G322"),
    "Boxes": ("N32221", "G322"),
}


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def read_series(path: Path) -> pd.DataFrame:
    """The Board's lines hold a code in quotes, a year, and up to twelve months."""
    found: dict[str, dict[pd.Period, float]] = {}
    for line in gzip.decompress(path.read_bytes()).decode("ascii").splitlines():
        code, year, *months = line.split()
        series = found.setdefault(code.strip('"'), {})
        for month, value in enumerate(months, 1):
            when = pd.Period(year=int(year), month=month, freq="M")
            if when in series:
                raise ValueError(f"{code} has two figures for {when}")
            series[when] = float(value)
    return pd.DataFrame({code: pd.Series(series) for code, series in found.items()}).sort_index()


def figures() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Output and capacity use: a row for every month, a column for every industry."""
    tables = []
    for part, (name, digest) in enumerate(
        (("output.txt.gz", OUTPUT_SHA256), ("use.txt.gz", USE_SHA256))
    ):
        _check(FOLDER / name, digest)
        series = read_series(FOLDER / name)
        tables.append(pd.DataFrame({ours: series[codes[part]] for ours, codes in PAIRS.items()}))
    return tables[0], tables[1]


def load(industry_zip: Path, factor_zip: Path) -> tuple[IndustryPanel, pd.DataFrame, pd.DataFrame]:
    industries = build_panel(
        _library_text(industry_zip, INDUSTRY_SHA256), _library_text(factor_zip, FACTOR_SHA256)
    )
    return industries, *figures()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("industry_zip", "factor_zip", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    target = args.out / "result.json"
    if target.exists():
        raise SystemExit(f"{target} exists; this batch runs once")
    result = run_once(*load(args.industry_zip, args.factor_zip))
    args.out.mkdir(parents=True, exist_ok=True)
    target.write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
