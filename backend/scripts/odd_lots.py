"""Run the look at companies' offers for their own shares once (ADR-574).

Usage: PYTHONPATH=. uv run python scripts/odd_lots.py check
       PYTHONPATH=. uv run python scripts/odd_lots.py run DAILY_ZIP OUT_DIR

`check` counts offers and prints no gain. `run` refuses to run twice. DAILY_ZIP is Kenneth French's
file of daily factors. The offers are in docs/evidence/ADR-574.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.odd_lots import bought, look

OFFERS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-574/offers.csv"
OFFERS_SHA256 = "c35a8029fcb5f7b2cd7da5dabba7aea9178c5be035151387104e190922e52d03"
DAILY_SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"


def _registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_market(path: Path) -> pd.Series:
    """Daily total returns of US shares."""
    with zipfile.ZipFile(_registered(path, DAILY_SHA256)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin1")
    rows = [[cell.strip() for cell in line.split(",")] for line in text.splitlines()]
    header = next(row for row in rows if row[0] == "" and "RF" in row)
    excess, bills = header.index("Mkt-RF"), header.index("RF")
    kept = [row for row in rows if len(row[0]) == 8 and row[0].isdigit()]
    returns = [(float(row[excess]) + float(row[bills])) / 100.0 for row in kept]
    return pd.Series(returns, index=pd.DatetimeIndex([row[0] for row in kept]))


def load_offers() -> pd.DataFrame:
    days = ["filed", "ended", "entry_day", "sale_day"]
    table = pd.read_csv(_registered(OFFERS, OFFERS_SHA256), dtype={"cik": str})
    for day in days:
        text = table[day].astype("string").str.replace(r"\.0$", "", regex=True)
        table[day] = pd.to_datetime(text.str.replace("-", "", regex=False), format="%Y%m%d")
    return table


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    stages.add_parser("check")
    added = stages.add_parser("run")
    added.add_argument("daily", type=Path)
    added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "check":
        offers = load_offers()
        held = offers[bought(offers)]
        years = held["filed"].dt.year.value_counts().sort_index()
        print(f"{len(offers)} offers, {len(held)} bought, {held['paid'].isna().sum()} withdrawn")
        print(", ".join(f"{year}: {count}" for year, count in years.items()))
        return
    if (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    result = look(load_offers(), load_market(args.daily))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
