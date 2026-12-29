"""Run the look at full moons, magnetic storms and weeks without Senate votes once (ADR-558).

Usage: PYTHONPATH=. uv run python scripts/moods_and_votes.py check DAILY_ZIP
       PYTHONPATH=. uv run python scripts/moods_and_votes.py run DAILY_ZIP OUT_DIR

`check` counts days and prints no return. `run` refuses to run twice. DAILY_ZIP is Kenneth French's
file of daily factors. The other two tables are in docs/evidence/ADR-558.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.moods_and_votes import START, days_tested, look, positions

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-558"
FIELD_SHA256 = "e378a2ec010342ba159238ce5ae282fa6a86dd62a48e81cb65d34a30277203e9"
VOTES_SHA256 = "01a77e606783fffc05118d8f76392bfd5a79a3e6af3a01da0fb6b5935278df93"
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


def load_field() -> pd.Series:
    table = pd.read_csv(registered(EVIDENCE / "field.csv", FIELD_SHA256), parse_dates=["day"])
    return table.set_index("day")["ap"].astype(float)


def load_votes() -> pd.DatetimeIndex:
    table = pd.read_csv(registered(EVIDENCE / "votes.csv", VOTES_SHA256), parse_dates=["day"])
    return pd.DatetimeIndex(table["day"])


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
    (market, bills), field, votes = load_days(args.daily), load_field(), load_votes()
    if args.stage == "check":
        for idea, part in positions(days_tested(market, START), field, votes).items():
            turns = int((part.diff().iloc[1:] != 0.0).sum())
            print(f"{idea}: {len(part)} days, 1.5 on {(part > 1.0).mean():.0%}, {turns} changes")
        return
    result = look(market, bills, field, votes)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
