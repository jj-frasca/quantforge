"""Judge the industries with mobile workers or shared kinds of workers, once (ADR-569).

Usage: PYTHONPATH=. uv run python scripts/kinds_of_work.py check INDUSTRY_ZIP FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/kinds_of_work.py run INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.industry_batch import IndustryPanel, build_panel, parse_sections
from app.research.lab.kinds_of_work import HELD, START, Work, look, scores
from app.research.lab.lean_stocks import highest

TABLES = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-569"
MOBILITY_SHA256 = "9d9a361184e5917ab8e7d6d9f059450ff6f9b90d7fa697ca4d60aad9d0f2faf8"
LINKS_SHA256 = "de3f4bf79b29e4be0a9e2b45cfe4fa30649998d85af921aa0f780edb3870f132"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"

Data = tuple[IndustryPanel, pd.Series, Work]


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def work() -> Work:
    """The stored tables. Each pair of industries is stored once and used both ways."""
    _check(TABLES / "mobility.csv", MOBILITY_SHA256)
    _check(TABLES / "links.csv", LINKS_SHA256)
    mobile = pd.read_csv(TABLES / "mobility.csv").pivot(
        index="year", columns="industry", values="mobility"
    )
    pairs = pd.read_csv(TABLES / "links.csv")
    names = mobile.columns
    alike = {}
    for year, rows in pairs.groupby("year"):
        half = rows.pivot(index="industry", columns="other", values="alike")
        half = half.reindex(index=names, columns=names).fillna(0.0)
        alike[int(str(year))] = half + half.T
    return Work(mobile, alike)


def load(industry_zip: Path, factor_zip: Path) -> Data:
    factors = _library_text(factor_zip, FACTOR_SHA256)
    (factor,) = parse_sections(factors).values()
    industries = build_panel(_library_text(industry_zip, INDUSTRY_SHA256), factors)
    return industries, factor["RF"] / 100.0, work()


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
    industries, bills, tables = load(args.industry_zip, args.factor_zip)
    if args.out is None:
        names = tables.mobile.columns
        chosen = pd.period_range(START - 1, END - 1, freq="M")
        live = (industries.firms[names] > 0).loc[chosen]
        for idea, score in scores(industries.value[names], tables, chosen).items():
            held = highest(score, live, HELD) > 0.0
            changed = held.astype(int).diff().abs().sum(axis=1).iloc[1:].mean() / 2.0
            print(f"{idea}: {len(chosen)} months, {HELD} of {live.sum(axis=1).min()} held")
            print(f"{changed:.2f} industries replaced a month")
            print(held.mean().round(2).to_dict())
        return
    found = look(industries, bills, tables)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(found.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
