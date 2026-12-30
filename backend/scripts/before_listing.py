"""Run the look at new preferred shares before their exchange listing once (ADR-585).

Usage: PYTHONPATH=. uv run python scripts/before_listing.py check ISSUES_CSV FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/before_listing.py run ISSUES_CSV FACTOR_ZIP OUT_DIR

`check` counts issues and days, and prints no gain. `run` refuses to run twice.
`docs/evidence/ADR-585/build.py` makes the issue table from public SEC files.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.before_listing import kept, look

ISSUES_SHA256 = "e3de9cb3fcf6ce6942893f96d0f438aea5801890267fd182218dabac9d73f16c"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"
START, END = "2010-01", "2026-10"


def registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_bills(path: Path) -> pd.Series:
    with zipfile.ZipFile(registered(path, FACTORS_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    column = next(row for row in rows if row[0] == "" and "RF" in row).index("RF")
    kept_rows = [row for row in rows if len(row[0]) == 6 and row[0].isdigit()]
    index = pd.PeriodIndex([f"{row[0][:4]}-{row[0][4:]}" for row in kept_rows], freq="M")
    return pd.Series([float(row[column]) / 100.0 for row in kept_rows], index=index)


def load_issues(path: Path) -> pd.DataFrame:
    return pd.read_csv(registered(path, ISSUES_SHA256), parse_dates=["bought", "listed", "sold"])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("issues", type=Path)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    issues, bills = load_issues(args.issues), load_bills(args.factors)
    if args.stage == "check":
        held = kept(issues)
        days = (held["sold"] - held["bought"]).dt.days
        print(
            f"{len(issues)} issues, {len(held)} fit in the account, held {days.median():.0f} days"
        )
        print(held.groupby(held["bought"].dt.year).size().to_dict())
        return
    result = look(issues, bills, START, END)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
