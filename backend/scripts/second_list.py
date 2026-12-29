"""Freeze the company pages that came after ADR-507's list, and look at them once (ADR-573).

Usage: PYTHONPATH=. uv run python scripts/second_list.py freeze
       PYTHONPATH=. uv run python scripts/second_list.py look RETURNS_CSV ENDED_CSV

The files are laid out as for scripts/forecast_record.py, without the INDEX column.
"""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from app.research.equity.forecast_record import LIMITS, Outcome, freeze
from app.research.equity.second_list import check_first_looks, repeat

DOCS = Path(__file__).resolve().parents[2] / "docs"
FIRST = DOCS / "evidence/ADR-507"
EVIDENCE = DOCS / "evidence/ADR-573"
FORECASTS = EVIDENCE / "forecasts.csv"
SHA256 = "d066892b16a066c603d6c90b863af79078e80705822a5d19772108a25c2f8848"


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, index_col="symbol", keep_default_na=False, na_values=[""])


def forecasts() -> pd.DataFrame:
    if _digest(FORECASTS) != SHA256:
        raise SystemExit("the frozen estimates have changed")
    return _read(FORECASTS)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("freeze")
    looking = commands.add_parser("look")
    looking.add_argument("returns", type=Path)
    looking.add_argument("ended", type=Path)
    args = parser.parse_args(argv)
    if args.command == "freeze":
        if FORECASTS.exists():
            raise SystemExit(f"{FORECASTS} exists; the estimates are frozen once")
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        pages = freeze(DOCS / "equity")
        later = pages.drop(index=_read(FIRST / "forecasts.csv").index)
        later.to_csv(FORECASTS, float_format="%.6f", lineterminator="\n")
        return
    target = EVIDENCE / "look.json"
    if target.exists():
        raise SystemExit(f"{target} exists; the look happens once")
    first = {}
    for months in LIMITS:
        saved = FIRST / f"look-{months}.json"
        if saved.exists():
            first[months] = Outcome.model_validate(json.loads(saved.read_text()))
    check_first_looks(first)
    returns = pd.read_csv(args.returns, index_col="month")
    returns.index = pd.PeriodIndex(returns.index, freq="M")
    ended = pd.read_csv(args.ended, index_col="symbol", keep_default_na=False)["month"]
    if not ended.index.is_unique:
        raise SystemExit("a company that ended is listed twice")
    exits = {str(symbol): pd.Period(month, "M") for symbol, month in ended.items()}
    found = repeat(forecasts(), returns, exits, first)
    files = {path.name: _digest(path) for path in (FORECASTS, args.returns, args.ended)}
    target.write_text(json.dumps(found.model_dump() | {"files": files}, indent=2) + "\n")


if __name__ == "__main__":
    main()
