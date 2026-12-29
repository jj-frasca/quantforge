"""Freeze the published company estimates, and later compare them with returns (ADR-507).

Usage: PYTHONPATH=. uv run python scripts/forecast_record.py freeze
       PYTHONPATH=. uv run python scripts/forecast_record.py opening OPENING_CSV
       PYTHONPATH=. uv run python scripts/forecast_record.py look RETURNS_CSV ENDED_CSV OPENING_CSV

OPENING_CSV has `symbol,date,price` with each company's close on 31 December 2026, for the same share
units as the estimate. It stays local, and only its checksum is published.

RETURNS_CSV has a `month` column, one column of monthly total returns for each frozen company, and
`INDEX` for the S&P 500 total return. ENDED_CSV has `symbol,month` for each company that stopped
trading, with the last month it has a return for.
"""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from app.research.equity.forecast_record import (
    FIRST_MONTH,
    LIMITS,
    Outcome,
    freeze,
    look,
    opening_prices,
)

DOCS = Path(__file__).resolve().parents[2] / "docs"
EVIDENCE = DOCS / "evidence/ADR-507"
FORECASTS = EVIDENCE / "forecasts.csv"
SHA256 = "efe76c3bfcbbbe2391200d656edaf8fe4e7034f83d8432fdb85b10767a9f14ed"


def forecasts() -> pd.DataFrame:
    if hashlib.sha256(FORECASTS.read_bytes()).hexdigest() != SHA256:
        raise SystemExit("the frozen estimates have changed")
    return pd.read_csv(FORECASTS, index_col="symbol", keep_default_na=False, na_values=[""])


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _months(table: pd.DataFrame, months: int) -> str:
    """Exact fingerprint of the first `months` of returns, so a later look must keep them."""
    ordered = table.iloc[:months].sort_index(axis=1)
    return hashlib.sha256(ordered.to_csv().encode()).hexdigest()


def _exits(ended: dict[str, pd.Period], months: int) -> str:
    """An exit in the last observed month is invisible in the returns prefix."""
    cutoff = FIRST_MONTH + months
    rows = sorted((symbol, str(month)) for symbol, month in ended.items() if month < cutoff)
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def _opening(path: Path) -> pd.Series:
    return opening_prices(pd.read_csv(path, keep_default_na=False), forecasts())


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("freeze")
    looking = commands.add_parser("look")
    looking.add_argument("returns", type=Path)
    looking.add_argument("ended", type=Path)
    looking.add_argument("opening", type=Path)
    commands.add_parser("opening").add_argument("opening", type=Path)
    args = parser.parse_args(argv)
    if args.command == "freeze":
        if FORECASTS.exists():
            raise SystemExit(f"{FORECASTS} exists; the estimates are frozen once")
        FORECASTS.parent.mkdir(parents=True, exist_ok=True)
        freeze(DOCS / "equity").to_csv(FORECASTS, float_format="%.6f", lineterminator="\n")
        return
    receipt = EVIDENCE / "opening.sha256"
    if args.command == "opening":
        if receipt.exists():
            raise SystemExit(f"{receipt} exists; the opening prices are recorded once")
        _opening(args.opening)
        receipt.write_text(_digest(args.opening) + "\n")
        return
    if not receipt.exists():
        raise SystemExit("record the opening prices first")
    if receipt.read_text().strip() != _digest(args.opening):
        raise SystemExit("the opening prices have changed")
    table = pd.read_csv(args.returns, index_col="month")
    table.index = pd.PeriodIndex(table.index, freq="M")
    target = EVIDENCE / f"look-{len(table)}.json"
    if target.exists():
        raise SystemExit(f"{target} exists; each look happens once")
    ended = pd.read_csv(args.ended, index_col="symbol", keep_default_na=False)["month"]
    if not ended.index.is_unique:
        raise SystemExit("a company that ended is listed twice")
    exits = {str(symbol): pd.Period(month, "M") for symbol, month in ended.items()}
    opening = _opening(args.opening)
    earlier = []
    for months in LIMITS:
        saved = EVIDENCE / f"look-{months}.json"
        if months < len(table) and saved.exists():
            record = json.loads(saved.read_text())
            if record["returns"] != _months(table, months):
                raise SystemExit(f"the first {months} months of returns have changed")
            if record.get("exits") != _exits(exits, months):
                raise SystemExit(
                    f"the first {months} months of exits have changed or are unverified"
                )
            earlier.append(Outcome.model_validate(record))
    outcome = look(
        forecasts(),
        table.drop(columns="INDEX"),
        table["INDEX"],
        exits,
        opening,
        earlier,
    )
    files = {
        name: _digest(path)
        for name, path in (
            ("forecasts.csv", FORECASTS),
            ("returns.csv", args.returns),
            ("ended.csv", args.ended),
            ("opening.csv", args.opening),
        )
    }
    target.write_text(
        json.dumps(
            outcome.model_dump()
            | {
                "returns": _months(table, len(table)),
                "exits": _exits(exits, len(table)),
                "files": files,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
