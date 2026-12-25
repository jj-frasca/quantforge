"""Run one stage of the pre-registered industry batch (ADR-499).

Usage: PYTHONPATH=. uv run python scripts/industry_batch.py screen INDUSTRY_ZIP FACTOR_ZIP OUT_DIR
       PYTHONPATH=. uv run python scripts/industry_batch.py confirm INDUSTRY_ZIP FACTOR_ZIP OUT_DIR

`confirm` needs the committed screen.json in OUT_DIR, fetches the S&P 500 total return index, and
refuses to run twice.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.industry_batch import (
    IndustryPanel,
    ScreenResult,
    build_panel,
    confirm,
    screen,
)

INDUSTRY_SHA256 = "13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e"
FACTOR_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def _read(path: Path, digest: str) -> str:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the registered file")
    with zipfile.ZipFile(path) as archive:
        (name,) = archive.namelist()
        return archive.read(name).decode("latin-1")


def load_panel(industry_zip: Path, factor_zip: Path) -> IndustryPanel:
    return build_panel(_read(industry_zip, INDUSTRY_SHA256), _read(factor_zip, FACTOR_SHA256))


def month_returns(closes: pd.Series) -> pd.Series:
    """Daily closes -> returns between month-end closes."""
    month = pd.DatetimeIndex(closes.index).tz_localize(None).to_period("M")
    return closes.groupby(month).last().pct_change()


def fetch_total_return_closes() -> pd.Series:
    import yfinance as yf  # type: ignore[import-untyped]

    history = yf.Ticker("^SP500TR").history(start="1999-12-01", auto_adjust=False)
    closes: pd.Series = history["Close"]
    return closes


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "confirm"))
    parser.add_argument("industry_zip", type=Path)
    parser.add_argument("factor_zip", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    screen_path, confirm_path = args.out / "screen.json", args.out / "confirm.json"
    target = screen_path if args.stage == "screen" else confirm_path
    if target.exists():
        raise SystemExit(f"{target} exists; each stage runs once")
    if args.stage == "confirm" and not screen_path.exists():
        raise SystemExit("run and commit the screen first")
    panel = load_panel(args.industry_zip, args.factor_zip)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.stage == "screen":
        payload = screen(panel).model_dump_json(indent=2)
    else:
        screened = ScreenResult.model_validate_json(screen_path.read_text())
        if not screened.survivors:
            raise SystemExit("no setting passed the screen, so the holdout stays closed")
        benchmark = month_returns(fetch_total_return_closes())
        benchmark.to_csv(args.out / "sp500-total-return-monthly.csv", header=["return"])
        payload = confirm(panel, benchmark, screened).model_dump_json(indent=2)
    target.write_text(payload + "\n")


if __name__ == "__main__":
    main()
