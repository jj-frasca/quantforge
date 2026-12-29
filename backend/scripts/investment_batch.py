"""Run the pre-registered investment batch once (ADR-528).

Usage: PYTHONPATH=. uv run python scripts/investment_batch.py INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.industry_batch import IndustryPanel, build_panel
from app.research.lab.industry_investment import run_once

TABLE = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-528/investment.csv.gz"
TABLE_SHA256 = "4a5f3e18570671340d58ebc8bb621991a322770d2c4ef18aa495c7b429d18c30"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def table() -> dict[str, pd.DataFrame]:
    """Investment, its research part and the real stock: a row for every year, a column for every industry."""
    _check(TABLE, TABLE_SHA256)
    rows = pd.read_csv(TABLE)
    return {
        name: rows.pivot(index="year", columns="industry", values=name)
        for name in ("investment", "research", "stock")
    }


def load(industry_zip: Path, factor_zip: Path) -> tuple[IndustryPanel, dict[str, pd.DataFrame]]:
    industries = build_panel(
        _library_text(industry_zip, INDUSTRY_SHA256), _library_text(factor_zip, FACTOR_SHA256)
    )
    return industries, table()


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
