"""Judge the industries with lean stocks or full order books, once (ADR-563).

Usage: PYTHONPATH=. uv run python scripts/lean_stocks.py check INDUSTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/lean_stocks.py run INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.industry_batch import IndustryPanel, build_panel, parse_sections
from app.research.lab.lean_stocks import HELD, START, highest, look, scores

TABLE = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-563/stocks.csv"
TABLE_SHA256 = "2f5f5affbc6505d9f7c6d608ef6eb8e9c76b2b3bd98e8a8e6cdfbaaa45ae353d"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

Data = tuple[IndustryPanel, pd.Series, dict[str, pd.DataFrame]]


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def table() -> dict[str, pd.DataFrame]:
    """Goods in stock, sales and new orders; orders only for industries that report them."""
    _check(TABLE, TABLE_SHA256)
    rows = pd.read_csv(TABLE)
    rows["month"] = pd.PeriodIndex(rows["month"], freq="M")
    wide = {
        name: rows.pivot(index="month", columns="industry", values=name)
        for name in ("stocks", "sales", "orders")
    }
    return {**wide, "orders": wide["orders"].dropna(axis=1, how="all")}


def load(industry_zip: Path, factor_zip: Path) -> Data:
    factors = _library_text(factor_zip, FACTOR_SHA256)
    (factor,) = parse_sections(factors).values()
    industries = build_panel(_library_text(industry_zip, INDUSTRY_SHA256), factors)
    return industries, factor["RF"] / 100.0, table()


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
    industries, bills, figures = load(args.industry_zip, args.factor_zip)
    if args.out is None:
        for idea, score in scores(figures).items():
            known = score.loc[START - 1 : END - 1]
            live = (industries.firms[known.columns] > 0).loc[known.index]
            held = highest(known, live, HELD[idea]) > 0.0
            changed = held.astype(int).diff().abs().sum(axis=1).iloc[1:].mean() / 2.0
            print(f"{idea}: {len(known)} months, {HELD[idea]} of {live.sum(axis=1).min()} held")
            print(f"{changed:.2f} industries replaced a month")
            print(held.mean().round(2).to_dict())
        return
    found = look(industries, bills, figures)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
