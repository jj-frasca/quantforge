"""Freeze the published company estimates, and later compare them with returns (ADR-507).

Usage: PYTHONPATH=. uv run python scripts/forecast_record.py freeze
       PYTHONPATH=. uv run python scripts/forecast_record.py look RETURNS_CSV ENDED_CSV

RETURNS_CSV has a `month` column, one column of monthly total returns for each frozen company, and
`INDEX` for the S&P 500 total return. ENDED_CSV has `symbol,month` for each company that stopped
trading, with the last month it has a return for.
"""

import argparse
import hashlib
from pathlib import Path

import pandas as pd

from app.research.equity.forecast_record import LIMITS, Outcome, freeze, look

DOCS = Path(__file__).resolve().parents[2] / "docs"
EVIDENCE = DOCS / "evidence/ADR-507"
FORECASTS = EVIDENCE / "forecasts.csv"
SHA256 = "efe76c3bfcbbbe2391200d656edaf8fe4e7034f83d8432fdb85b10767a9f14ed"


def forecasts() -> pd.DataFrame:
    if hashlib.sha256(FORECASTS.read_bytes()).hexdigest() != SHA256:
        raise SystemExit("the frozen estimates have changed")
    return pd.read_csv(FORECASTS, index_col="symbol", keep_default_na=False, na_values=[""])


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
        FORECASTS.parent.mkdir(parents=True, exist_ok=True)
        freeze(DOCS / "equity").to_csv(FORECASTS, float_format="%.6f", lineterminator="\n")
        return
    table = pd.read_csv(args.returns, index_col="month")
    table.index = pd.PeriodIndex(table.index, freq="M")
    target = EVIDENCE / f"look-{len(table)}.json"
    if target.exists():
        raise SystemExit(f"{target} exists; each look happens once")
    ended = pd.read_csv(args.ended, index_col="symbol", keep_default_na=False)["month"]
    earlier = [
        Outcome.model_validate_json((EVIDENCE / f"look-{months}.json").read_text())
        for months in LIMITS
        if months < len(table) and (EVIDENCE / f"look-{months}.json").exists()
    ]
    outcome = look(
        forecasts(),
        table.drop(columns="INDEX"),
        table["INDEX"],
        {str(symbol): pd.Period(month, "M") for symbol, month in ended.items()},
        earlier,
    )
    target.write_text(outcome.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
