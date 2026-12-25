"""Run one stage of the pre-registered calendar batch (ADR-502).

Usage: PYTHONPATH=. uv run python scripts/calendar_batch.py screen DAILY_FACTOR_ZIP OUT_DIR
       PYTHONPATH=. uv run python scripts/calendar_batch.py confirm DAILY_FACTOR_ZIP OUT_DIR

`confirm` needs the committed screen.json, fetches the S&P 500 total return index, and refuses to
run twice. The index itself is not saved.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.calendar_batch import DayPanel, confirm, screen
from app.research.lab.industry_batch import ScreenResult, eligible
from app.research.lab.sp500 import fetch_total_return_closes

SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"


def load_panel(path: Path) -> DayPanel:
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise SystemExit(f"{path} is not the registered file")
    with zipfile.ZipFile(path) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    days = [row for row in rows if len(row[0]) == 8 and row[0].isdigit()]
    index = pd.to_datetime([row[0] for row in days], format="%Y%m%d")
    excess, bills = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in days], index=index)
        for name in ("Mkt-RF", "RF")
    )
    return DayPanel(excess + bills, bills)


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
        screened = eligible(ScreenResult.model_validate_json(screen_path.read_text()))
        if not screened.survivors:
            raise SystemExit("no survivor can still be a lead, so the holdout stays closed")
        closes = fetch_total_return_closes()
        closes.index = pd.DatetimeIndex(closes.index).tz_localize(None).normalize()
        payload = confirm(panel, closes.pct_change(), screened).model_dump_json(indent=2)
    target.write_text(payload + "\n")


if __name__ == "__main__":
    main()
