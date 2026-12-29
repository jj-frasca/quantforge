"""Run the pre-registered test of large winners outside the United States, once (ADR-504).

Usage: PYTHONPATH=. uv run python scripts/winners_abroad.py DATA_DIR OUT_DIR

DATA_DIR holds the files named in FILES.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.industry_batch import parse_sections
from app.research.lab.winners_abroad import region_returns, run_once

REGIONS = ("Europe", "Japan", "Asia_Pacific_ex_Japan")
FILES = {
    "Europe_25_Portfolios_ME_Prior_12_2.zip": "7a22050866af6dc264ec05cf0a6ea22aa4d13a7de774d8f2d3cbc7960386dc5a",
    "Europe_3_Factors.zip": "a8615ddb136af22e47608f1f01249cc369878b2d6f3556427fa63e05d6ca782f",
    "Japan_25_Portfolios_ME_Prior_12_2.zip": "abbf9d49c8097be4d7f2b49ade139a35d1c20a73d39f7462404945c260d55fdc",
    "Japan_3_Factors.zip": "b1e51fe866d4bd8ef0627247299ee13926ed7a6025f08c5570a7cba7d5bcafc7",
    "Asia_Pacific_ex_Japan_25_Portfolios_ME_Prior_12_2.zip": "16c0f16fb069fe97a4d4cb4d704425c7b500aa891984147814b8b997c10b76ff",
    "Asia_Pacific_ex_Japan_3_Factors.zip": "82ca45aa38a741300d34ef4692e774c0f52f9623979219b6ee65b6a0f72d143a",
    "F-F_Research_Data_Factors_CSV.zip": "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba",
}


def _read(folder: Path, name: str) -> str:
    if hashlib.sha256((folder / name).read_bytes()).hexdigest() != FILES[name]:
        raise SystemExit(f"{name} is not the registered file")
    with zipfile.ZipFile(folder / name) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def _market(folder: Path, name: str) -> pd.Series:
    factors = next(iter(parse_sections(_read(folder, name)).values())) / 100.0
    return factors["Mkt-RF"] + factors["RF"]


def load(folder: Path) -> tuple[dict[str, pd.DataFrame], pd.Series]:
    regions = {
        region: region_returns(
            _read(folder, f"{region}_25_Portfolios_ME_Prior_12_2.zip"),
            _market(folder, f"{region}_3_Factors.zip"),
        )
        for region in REGIONS
    }
    return regions, _market(folder, "F-F_Research_Data_Factors_CSV.zip")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    target = args.out / "result.json"
    if target.exists():
        raise SystemExit(f"{target} exists; this test runs once")
    result = run_once(*load(args.data))
    args.out.mkdir(parents=True, exist_ok=True)
    target.write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
