"""Run the look at views of Wikipedia pages on economics once (ADR-559).

Usage: PYTHONPATH=. uv run python scripts/calm_attention.py check DAILY_ZIP
       PYTHONPATH=. uv run python scripts/calm_attention.py run DAILY_ZIP OUT_DIR

`check` counts pages and weeks and prints no return. `run` refuses to run twice. DAILY_ZIP is
Kenneth French's file of daily factors. The weekly views are in docs/evidence/ADR-559.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.calm_attention import START, look, rises
from app.research.lab.moods_and_votes import days_tested

VIEWS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-559/views.csv.gz"
VIEWS_SHA256 = "3f276c48d4eb8e1d907c64737183ab59ea197037a017c9b06cdd5957800d70bf"
DAILY_SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"


def registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_days(path: Path) -> tuple[pd.Series, pd.Series]:
    """Daily total returns of the market and of bills."""
    with zipfile.ZipFile(registered(path, DAILY_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    kept = [row for row in rows if len(row[0]) == 8 and row[0].isdigit()]
    index = pd.DatetimeIndex([row[0] for row in kept])
    excess, bills = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in kept], index=index)
        for name in ("Mkt-RF", "RF")
    )
    return excess + bills, bills


def load_views() -> pd.DataFrame:
    table = pd.read_csv(registered(VIEWS, VIEWS_SHA256), parse_dates=["week"])
    return table.set_index("week").astype(float)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("daily", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (market, bills), views = load_days(args.daily), load_views()
    if args.stage == "check":
        rise = rises(views)
        print(f"{views.shape[1]} pages, {len(rise)} weeks, views rose in {(rise > 0.0).mean():.0%}")
        print(f"{len(days_tested(market, START))} trading days")
        return
    result = look(market, bills, views)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
