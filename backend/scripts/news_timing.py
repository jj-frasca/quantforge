"""Run the look at newspaper counts and US shares once (ADR-553).

Usage: PYTHONPATH=. uv run python scripts/news_timing.py check FACTOR_ZIP
       PYTHONPATH=. uv run python scripts/news_timing.py run FACTOR_ZIP OUT_DIR

`check` counts months and prints no return. `run` refuses to run twice. The counts of news are in
docs/evidence/ADR-553, under their authors' Creative Commons licence.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.bonds_on_top import END
from app.research.lab.news_timing import START, look, positions

NEWS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-553/news.csv"

NEWS_SHA256 = "58fdc9f46a021a86ecba8ab6e2ca3c2916d6bf5614ff9c543ca326d6570753ab"
FACTORS_SHA256 = "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba"


def registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_months(path: Path) -> tuple[pd.Series, pd.Series]:
    """Monthly total returns of the market and of bills."""
    with zipfile.ZipFile(registered(path, FACTORS_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    kept = [row for row in rows if len(row[0]) == 6 and row[0].isdigit()]
    index = pd.PeriodIndex([f"{row[0][:4]}-{row[0][4:]}" for row in kept], freq="M")
    excess, bills = (
        pd.Series([float(row[header.index(name)]) / 100.0 for row in kept], index=index)
        for name in ("Mkt-RF", "RF")
    )
    return excess + bills, bills


def load_news(path: Path = NEWS) -> pd.DataFrame:
    table = pd.read_csv(registered(path, NEWS_SHA256))
    return table.set_index(pd.PeriodIndex(table.pop("month"), freq="M"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    for stage in ("check", "run"):
        added = stages.add_parser(stage)
        added.add_argument("factors", type=Path)
        if stage == "run":
            added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    (market, bills), news = load_months(args.factors), load_news()
    if args.stage == "check":
        for idea, part in positions(news).loc[START:END].items():
            turns = int((part.diff().iloc[1:] != 0.0).sum())
            print(f"{idea}: {len(part)} months, 1.5 in {(part > 1.0).mean():.0%}, {turns} changes")
        return
    result = look(market, bills, news)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
