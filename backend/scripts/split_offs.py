"""Run the look at small holders in split-off offers once (ADR-581).

Usage: PYTHONPATH=. uv run python scripts/split_offs.py check
       PYTHONPATH=. uv run python scripts/split_offs.py run PRICES DAILY_ZIP OUT_DIR

`check` counts offers and prints no gain. `run` refuses to run twice. PRICES holds closes around
each offer and stays outside the repository. DAILY_ZIP is Kenneth French's daily factors.
"""

import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd

from app.research.lab.split_offs import look

OFFERS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-581/offers.csv"
OFFERS_SHA256 = "bf93b392f7adba1c487ba05a94c3af2fb57dc4bd58fb3c786e0ac1dc517663bd"
PRICES_SHA256 = "383773626c9a45b543a8ed1d05ccd8427b21220eea75d173cfcd1bd7fd14dfbc"
DAILY_SHA256 = "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa"


def _registered(path: Path, checksum: str) -> Path:
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{path} is not the registered file")
    return path


def load_offers() -> pd.DataFrame:
    path = _registered(OFFERS, OFFERS_SHA256)
    return pd.read_csv(path, parse_dates=["filed", "scheduled", "final"])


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


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    stages.add_parser("check")
    added = stages.add_parser("run")
    added.add_argument("prices", type=Path)
    added.add_argument("daily", type=Path)
    added.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.stage == "run" and (args.out / "result.json").exists():
        raise SystemExit("the look was already taken; it runs once")
    offers = load_offers()
    if args.stage == "check":
        print(offers.groupby(offers["scheduled"].dt.year).size().to_dict())
        return
    prices = pd.read_csv(_registered(args.prices, PRICES_SHA256), parse_dates=["day"])
    result = look(offers, prices, load_market(args.daily))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "result.json").write_text(result.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
