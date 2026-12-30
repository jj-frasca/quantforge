"""Write the opening prices for the forward test of the company estimates (ADR-507).

Run once in the first days of January 2027, from backend/, with a file outside the repository:
    PYTHONPATH=. uv run python scripts/frozen_opening_prices.py OPENING_CSV --closes CLOSES --splits SPLITS
    PYTHONPATH=. uv run python scripts/forecast_record.py opening OPENING_CSV
Use only pre-cleared local evidence described in FINDING-610. Keep the file: every look needs it. Commit only the checksum that the second command writes.
"""

import argparse
from datetime import date
from pathlib import Path

import pandas as pd

from app.research.equity.forecast_record import OPENING_DAY, opening_prices

FORECASTS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-507/forecasts.csv"
OLDEST_PRICE = date(2026, 12, 8)
# Estimates for another share class than the one in their symbol.
PRICED_AS = {"HEI": "HEI-A"}
FAR = 0.12


def quoted(symbol: str) -> str:
    return PRICED_AS.get(symbol, symbol.replace(".", "-"))


def opening_table(estimates: pd.Series, closes: pd.DataFrame, splits: pd.DataFrame) -> pd.DataFrame:
    """The close of `OPENING_DAY` for each frozen company, in the share units of its estimate."""
    split = [s for s in estimates.index if splits[quoted(s)].fillna(0.0).ne(0.0).any()]
    if split:
        raise ValueError(f"split since the estimates: {', '.join(split)}")
    if pd.Timestamp(OPENING_DAY) not in closes.index:
        raise ValueError(f"no closes for {OPENING_DAY}")
    day = closes.loc[pd.Timestamp(OPENING_DAY)]
    prices = [float(day[quoted(symbol)]) for symbol in estimates.index]
    table = pd.DataFrame({"symbol": estimates.index, "date": OPENING_DAY, "price": prices})
    missing = table.loc[table["price"].isna(), "symbol"]
    if len(missing):
        raise ValueError(f"no close on {OPENING_DAY}: {', '.join(missing)}")
    return table


def moved(estimates: pd.Series, table: pd.DataFrame) -> list[str]:
    change = table.set_index("symbol")["price"] / estimates - 1.0
    return [f"{symbol} {move:+.1%}" for symbol, move in change.items() if abs(move) > FAR]


def _evidence(path: Path, columns: list[str], symbols: list[str]) -> pd.DataFrame:
    # Open locally. Never pass a caller-supplied URL to a downloader or pandas.
    with path.open(encoding="utf-8", newline="") as handle:
        rows = pd.read_csv(handle, dtype=str, keep_default_na=False)
    if list(rows.columns) != columns or not isinstance(rows.index, pd.RangeIndex):
        raise ValueError(f"expected {columns}")
    if sorted(rows["symbol"]) != sorted(symbols) or rows["source"].str.strip().eq("").any():
        raise ValueError("require one attributed row per quoted share class")
    return rows.set_index("symbol").loc[symbols]


def _day(value: str) -> date:
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("expected YYYY-MM-DD")
    return day


def from_files(estimates: pd.Series, closes: Path, splits: Path) -> pd.DataFrame:
    symbols = [quoted(symbol) for symbol in estimates.index]
    prices = _evidence(closes, ["symbol", "date", "price", "as_of", "source"], symbols)
    actions = _evidence(splits, ["symbol", "start", "through", "split_count", "source"], symbols)
    if not prices["date"].eq(OPENING_DAY).all():
        raise ValueError(f"only {OPENING_DAY} closes are permitted")
    for symbol in symbols:
        snapshot = _day(prices.at[symbol, "as_of"])
        if not (
            _day(actions.at[symbol, "start"]) <= OLDEST_PRICE
            and _day(actions.at[symbol, "through"]) >= snapshot >= _day(OPENING_DAY)
        ):
            raise ValueError(f"incomplete split coverage for {symbol}")
    if not actions["split_count"].eq("0").all():
        raise ValueError("split or missing evidence of zero splits since the estimates")
    table = opening_table(
        estimates,
        pd.DataFrame([prices["price"].astype(float)], index=[pd.Timestamp(OPENING_DAY)]),
        pd.DataFrame([actions["split_count"].astype(int)]),
    )
    opening_prices(table, estimates.to_frame("price"))
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--closes", required=True, type=Path)
    parser.add_argument("--splits", required=True, type=Path)
    args = parser.parse_args()
    if args.target.exists():
        raise SystemExit(f"{args.target} exists")
    frozen = pd.read_csv(FORECASTS, index_col="symbol", keep_default_na=False, na_values=[""])
    estimates = frozen["price"]
    table = from_files(estimates, args.closes, args.splits)
    print("moved more than 12 %, check each:", ", ".join(moved(estimates, table)) or "none")
    table.to_csv(args.target, index=False, mode="x")


if __name__ == "__main__":
    main()
