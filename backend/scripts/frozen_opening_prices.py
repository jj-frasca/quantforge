"""Write the opening prices for the forward test of the company estimates (ADR-507).

Run once in the first days of January 2027, from backend/, with a file outside the repository:
    PYTHONPATH=. uv run python scripts/frozen_opening_prices.py OPENING_CSV
    PYTHONPATH=. uv run python scripts/forecast_record.py opening OPENING_CSV
Keep the file: every look needs it. Commit only the checksum that the second command writes.
"""

import sys
from datetime import date
from pathlib import Path

import pandas as pd

from app.research.equity.forecast_record import OPENING_DAY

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


def main() -> None:
    import yfinance as yf  # type: ignore[import-untyped]

    target = Path(sys.argv[1])
    if target.exists():
        raise SystemExit(f"{target} exists")
    frozen = pd.read_csv(FORECASTS, index_col="symbol", keep_default_na=False, na_values=[""])
    estimates = frozen["price"]
    found = yf.download(
        [quoted(symbol) for symbol in estimates.index],
        start=OLDEST_PRICE.isoformat(),
        auto_adjust=False,
        actions=True,
        progress=False,
    )
    table = opening_table(estimates, found["Close"], found["Stock Splits"])
    print("moved more than 12 %, check each:", ", ".join(moved(estimates, table)) or "none")
    table.to_csv(target, index=False)


if __name__ == "__main__":
    main()
