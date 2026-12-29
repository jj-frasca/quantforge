"""Judge the industries chosen by how they move with inflation, once (ADR-571).

Usage: PYTHONPATH=. uv run python scripts/inflation_risk.py check INDUSTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/inflation_risk.py run INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.industry_batch import IndustryPanel, build_panel, parse_sections
from app.research.lab.inflation_risk import HELD, START, loadings, look, shocks
from app.research.lab.lean_stocks import highest

TABLE = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-571/prices.csv"
TABLE_SHA256 = "8639f00aa1a195b30076182e3386ed5536e2b210d9359c42e29cc49583839d35"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

Data = tuple[IndustryPanel, pd.Series, pd.Series]


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def prices() -> pd.Series:
    """Prices were not counted in October 2025; the table marks them with a dash."""
    _check(TABLE, TABLE_SHA256)
    table = pd.read_csv(TABLE, index_col="month", na_values="-")
    return table["prices"].set_axis(pd.PeriodIndex(table.index, freq="M"))


def load(industry_zip: Path, factor_zip: Path) -> Data:
    factors = _library_text(factor_zip, FACTOR_SHA256)
    (factor,) = parse_sections(factors).values()
    industries = build_panel(_library_text(industry_zip, INDUSTRY_SHA256), factors)
    return industries, factor["RF"] / 100.0, prices()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "run"))
    parser.add_argument("industry_zip", type=Path)
    parser.add_argument("factor_zip", type=Path)
    parser.add_argument("out", type=Path, nargs="?")
    args = parser.parse_args(argv)
    if (args.mode == "run") != (args.out is not None):
        parser.error("run needs OUT_DIR, and check takes none")
    if args.out is not None and (args.out / "result.json").exists():
        raise SystemExit(f"{args.out / 'result.json'} exists; this batch runs once")
    industries, bills, table = load(args.industry_zip, args.factor_zip)
    if args.out is None:
        chosen = pd.period_range(START - 1, END - 1, freq="M")
        live = (industries.value.notna() & (industries.firms > 0)).loc[chosen]
        score = -loadings(industries.value, bills, shocks(table), chosen)
        held = highest(score, live, HELD) > 0.0
        ranked = (score.notna() & live).sum(axis=1).min()
        changed = held.astype(int).diff().abs().sum(axis=1).iloc[1:].mean() / 2.0
        print(f"{len(chosen)} months, {HELD} of at least {ranked} held")
        print(f"{changed:.2f} industries replaced a month")
        print(held.mean().round(2).to_dict())
        return
    found = look(industries, bills, table)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
