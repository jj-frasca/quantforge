"""Judge the industries with the fewest undelivered shares, once (ADR-572).

Usage: PYTHONPATH=. uv run python scripts/undelivered_shares.py check INDUSTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/undelivered_shares.py run INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.industry_batch import IndustryPanel, build_panel, parse_sections
from app.research.lab.lean_stocks import highest
from app.research.lab.undelivered_shares import HELD, START, look, scores

FOLDER = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-572"
TABLES = {
    "undelivered.csv": "31c0b6325ac1e8423058371e2e91040834f4578121ae2d22c944fe56a39cc890",
    "companies.csv": "0318545edd8dc80f4349f6087566dc614e02f24cffcb9223ce2d9745c2640836",
}
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

Data = tuple[IndustryPanel, pd.Series, pd.DataFrame, pd.DataFrame]


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    found = []
    for name, digest in TABLES.items():
        _check(FOLDER / name, digest)
        table = pd.read_csv(FOLDER / name, index_col="month")
        found.append(table.set_axis(pd.PeriodIndex(table.index, freq="M"), axis=0))
    return found[0], found[1]


def load(industry_zip: Path, factor_zip: Path) -> Data:
    factors = _library_text(factor_zip, FACTOR_SHA256)
    (factor,) = parse_sections(factors).values()
    industries = build_panel(_library_text(industry_zip, INDUSTRY_SHA256), factors)
    return industries, factor["RF"] / 100.0, *tables()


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
    industries, bills, undelivered, companies = load(args.industry_zip, args.factor_zip)
    if args.out is None:
        chosen = pd.period_range(START - 1, END - 1, freq="M")
        live = (industries.firms > 0).loc[chosen]
        score = scores(undelivered, companies, chosen)[industries.value.columns]
        held = highest(score, live, HELD) > 0.0
        changed = held.astype(int).diff().abs().sum(axis=1).iloc[1:].mean() / 2.0
        ranked = score.where(live).notna().sum(axis=1).min()
        print(f"{len(chosen)} months, {HELD} of at least {ranked} held")
        print(f"{changed:.2f} industries replaced a month")
        print(held.mean().round(2).to_dict())
        return
    found = look(industries, bills, undelivered, companies)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
