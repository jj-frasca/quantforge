"""Run the pre-registered insider buying test once (ADR-505).

Usage: PYTHONPATH=. uv run python scripts/insider_buying.py INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.industry_batch import IndustryPanel, build_panel
from app.research.lab.insider_buying import run_once

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence"
BUYERS = EVIDENCE / "ADR-505/insider-buyers.csv.gz"
COUNTS = EVIDENCE / "ADR-503/filing-counts.csv.gz"
SHA256 = {
    BUYERS: "b00ce9decb0db6bd51461efc9191ead9b546541f53f08015c055a7eac551f80b",
    COUNTS: "f406d8cef7e10fd95604e600421961a65968cac3149a89ba1b253134b61db848",
}
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def _table(path: Path, column: str) -> pd.DataFrame:
    _check(path, SHA256[path])
    rows = pd.read_csv(path)
    rows["month"] = pd.PeriodIndex(rows["month"], freq="M")
    return rows.pivot(index="month", columns="industry", values=column).astype(float)


def tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Companies with an insider purchase, and active companies, over the same months."""
    buyers, active = _table(BUYERS, "buyers"), _table(COUNTS, "active")
    return buyers, active.reindex(buyers.index)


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
        raise SystemExit(f"{target} exists; this test runs once")
    result = run_once(*load(args.industry_zip, args.factor_zip))
    args.out.mkdir(parents=True, exist_ok=True)
    target.write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
