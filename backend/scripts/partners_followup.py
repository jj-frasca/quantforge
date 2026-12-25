"""Run the pre-registered follow-up of `partners_year` once (ADR-511).

Usage: PYTHONPATH=. uv run python scripts/partners_followup.py INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.industry_batch import IndustryPanel, build_panel
from app.research.lab.partners_followup import run_once

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence"
EARLY_SHA256 = "d098b06709e4f89af164b68ac286a427887faaf6cf42583ff63622a9f740ad9b"
LATE_SHA256 = "2ebed370994b45f74a440a9f5522ec70ef7d040c4b0dde30f7989a9a4aed62a1"
INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def _check(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")


def _library_text(path: Path, digest: str) -> str:
    _check(path, digest)
    with zipfile.ZipFile(path) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def sales() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sales between groups of industries, from the early tables and from the late ones."""
    early, late = (EVIDENCE / record / "sales.csv.gz" for record in ("ADR-511", "ADR-510"))
    _check(early, EARLY_SHA256)
    _check(late, LATE_SHA256)
    return pd.read_csv(early), pd.read_csv(late)


def load(industry_zip: Path, factor_zip: Path) -> tuple[IndustryPanel, pd.DataFrame, pd.DataFrame]:
    industries = build_panel(
        _library_text(industry_zip, INDUSTRY_SHA256), _library_text(factor_zip, FACTOR_SHA256)
    )
    return industries, *sales()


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
