"""Run one stage of the pre-registered large-company batch (ADR-501).

Usage: PYTHONPATH=. uv run python scripts/style_batch.py screen DATA_DIR OUT_DIR
       PYTHONPATH=. uv run python scripts/style_batch.py confirm DATA_DIR OUT_DIR

DATA_DIR holds the files named in FILES. `confirm` needs the committed screen.json, fetches the
S&P 500 total return index into DATA_DIR, and refuses to run twice.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

from app.research.lab.industry_batch import ScreenResult, parse_sections
from app.research.lab.sp500 import fetch_total_return_closes, month_returns
from app.research.lab.style_batch import SORTS, StylePanel, build_panel, confirm, screen

FILES = {
    "trend": (
        "25_Portfolios_ME_Prior_12_2.zip",
        "2269de816422641ed16194cf04ed8d4eca428ef46f883f72ef09378042ea900e",
    ),
    "month": (
        "25_Portfolios_ME_Prior_1_0.zip",
        "40cb5ae6ed7e7532a6dd076683dc2712c6bb7ce2cc55e969b46ec0b18d48fa90",
    ),
    "own_risk": (
        "25_Portfolios_ME_RESVAR_5x5.zip",
        "6027ff0c41ef0a3b17aa68a8118125d2ac0c695f6c896845ccc645b0d6def0ce",
    ),
    "risk": (
        "25_Portfolios_ME_VAR_5x5.zip",
        "0b3b9ee8ee80009a944a7413bb986bd8aca6009257d6368f44d27da5e67ca93c",
    ),
    "long": (
        "25_Portfolios_ME_Prior_60_13.zip",
        "d2fed537c39c710bfe2ccff5fea513972ca7b286518ea0f848cc2fe0474ac83c",
    ),
    "beta": (
        "25_Portfolios_ME_BETA_5x5.zip",
        "701e60d0e479afd528af6f2c939d5ee30ce848b4aeea2faa02f8ca53df5f7d0c",
    ),
    "market": (
        "F-F_Research_Data_Factors_CSV.zip",
        "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba",
    ),
}


def _read(folder: Path, key: str) -> str:
    name, digest = FILES[key]
    if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{name} is not the registered file")
    with zipfile.ZipFile(folder / name) as archive:
        return archive.read(archive.namelist()[0]).decode("latin1")


def load_panel(folder: Path) -> StylePanel:
    factors = next(iter(parse_sections(_read(folder, "market")).values())) / 100.0
    return build_panel(
        {sort: _read(folder, sort) for sort in SORTS}, factors["Mkt-RF"] + factors["RF"]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "confirm"))
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    screen_path, confirm_path = args.out / "screen.json", args.out / "confirm.json"
    target = screen_path if args.stage == "screen" else confirm_path
    if target.exists():
        raise SystemExit(f"{target} exists; each stage runs once")
    if args.stage == "confirm" and not screen_path.exists():
        raise SystemExit("run and commit the screen first")
    panel = load_panel(args.data)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.stage == "screen":
        payload = screen(panel).model_dump_json(indent=2)
    else:
        screened = ScreenResult.model_validate_json(screen_path.read_text())
        if not screened.survivors:
            raise SystemExit("no idea passed the screen, so the holdout stays closed")
        benchmark = month_returns(fetch_total_return_closes())
        benchmark.to_csv(args.data / "sp500-total-return-monthly.csv", header=["return"])
        payload = confirm(panel, benchmark, screened).model_dump_json(indent=2)
    target.write_text(payload + "\n")


if __name__ == "__main__":
    main()
