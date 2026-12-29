"""Run the pre-registered ideas about who buys once (ADR-532).

Usage: PYTHONPATH=. uv run python scripts/buyers_batch.py INDUSTRY_ZIP FACTOR_ZIP OUT
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from app.research.lab.buyers_batch import run_once
from app.research.lab.industry_batch import IndustryPanel, build_panel

FOLDER = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-532"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
BUYERS_SHA256 = "7563ebce36f54028c36e280e8f414d8f4b2a706206cbcfaab4ab5a74f6fcdafe"
DOLLAR_SHA256 = "8c01f147277e98b2af165b96a5c0e6efe430d6dbd4bddd92e2015569fdc391b2"
# The Board stopped its index of major currencies then.
SWITCH = pd.Period("2018-12", "M")


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def yearly_change(indices: pd.DataFrame) -> pd.Series:
    """The dollar's change over 12 months: the older index to December 2018, then the newer one."""
    if (np.diff(indices.index.asi8) != 1).any():
        raise ValueError("months must be consecutive")
    changes = np.log(indices).diff(12)
    old = indices.index <= SWITCH
    return changes["major"].where(old, changes["advanced"])


def tables() -> tuple[pd.DataFrame, pd.Series]:
    """Sales to governments and abroad by table and group, and the dollar's yearly change."""
    _check(FOLDER / "buyers.csv.gz", BUYERS_SHA256)
    _check(FOLDER / "dollar.csv", DOLLAR_SHA256)
    dollar = pd.read_csv(FOLDER / "dollar.csv")
    dollar.index = pd.PeriodIndex(dollar.pop("month"), freq="M")
    return pd.read_csv(FOLDER / "buyers.csv.gz"), yearly_change(dollar)


def load(industry_zip: Path, factor_zip: Path) -> tuple[IndustryPanel, pd.DataFrame, pd.Series]:
    industries = build_panel(
        _library_text(industry_zip, INDUSTRY_SHA256), _library_text(factor_zip, FACTOR_SHA256)
    )
    return industries, *tables()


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
