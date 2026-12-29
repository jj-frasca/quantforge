"""Run the announcement-day look once (ADR-533).

Usage: PYTHONPATH=. uv run python scripts/announcement_days.py check DAILY_FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/announcement_days.py run DAILY_FACTOR_ZIP OUT_DIR

`check` counts days and prints no return. `run` refuses to run twice.
"""

import argparse
import csv
import hashlib
import zipfile
from collections import defaultdict
from datetime import date
from pathlib import Path

import pandas as pd

from app.research.lab.announcement_days import END, IDEAS, MORE, look, shares
from app.research.lab.calendar_batch import DayPanel

DATES = Path(__file__).parents[2] / "docs/evidence/ADR-533/dates.csv"
DATES_SHA256 = "a8e0b3a1135e9d230eca18d935418bf316fdd7e1f4b07e415d814b9f3946b05b"
RETURNS_SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"


def registered(path: Path, checksum: str) -> bytes:
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return content


def load_dates() -> dict[str, set[date]]:
    dates: dict[str, set[date]] = defaultdict(set)
    for row in csv.DictReader(registered(DATES, DATES_SHA256).decode().splitlines()):
        dates[row["kind"]].add(date.fromisoformat(row["date"]))
    return dates


def load_panel(path: Path) -> DayPanel:
    registered(path, RETURNS_SHA256)
    with zipfile.ZipFile(path) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    days = [row for row in rows if len(row[0]) == 8 and row[0].isdigit() and row[0] >= "1994"]
    index = pd.to_datetime([row[0] for row in days], format="%Y%m%d")
    excess, bills = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in days], index=index)
        for name in ("Mkt-RF", "RF")
    )
    return DayPanel(excess + bills, bills)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("data", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    panel, dates = load_panel(args.data), load_dates()
    if args.stage == "check":
        for name, share in shares(panel.until(END), dates).items():
            more = share == MORE
            start = IDEAS[name].start.start_time
            print(
                name,
                "held more on",
                int(more.loc[:start].sum()),
                "days before the test and",
                int(more.loc[start:].sum()),
                "of",
                len(more.loc[start:]),
                "in it",
            )
        trading = set(panel.index.date)
        for kind, days in dates.items():
            closed = sorted(
                day for day in days if day <= panel.index[-1].date() and day not in trading
            )
            print(kind, "days when the exchange was shut:", *closed)
        return
    result = look(panel, dates)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
