"""Run the pre-registered idea on ages and demand once (ADR-531).

Usage: PYTHONPATH=. uv run python scripts/age_demand.py INDUSTRY_ZIP FACTOR_ZIP OUT
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.age_demand import run_once
from app.research.lab.industry_batch import IndustryPanel, build_panel

FOLDER = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-531"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
PEOPLE_SHA256 = "43ecd84d9e0f7260eec90751b79e08789684ca7d208871282699cf63af21a772"
SPENDING_SHA256 = "ea3b4700d470e71f557891f09026cd5c8009d2a0988071379ca9976c83536096"


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    """People by year and age, and what each age group of households spends in all, by industry."""
    _check(FOLDER / "population.csv", PEOPLE_SHA256)
    _check(FOLDER / "spending.csv", SPENDING_SHA256)
    people = pd.read_csv(FOLDER / "population.csv").pivot(
        index="year", columns="age", values="thousands"
    )
    survey = pd.read_csv(FOLDER / "spending.csv").set_index("industry").drop(columns="item")
    survey.columns = survey.columns.astype(int)
    means = survey.iloc[1:].groupby(level=0, sort=False).sum()
    return people, means * survey.iloc[0]


def load(industry_zip: Path, factor_zip: Path) -> tuple[IndustryPanel, pd.DataFrame, pd.DataFrame]:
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
