"""Month-end returns of the S&P 500 total return index, for the pre-registered batches."""

import pandas as pd


def month_returns(closes: pd.Series) -> pd.Series:
    """Daily closes -> returns between month-end closes."""
    month = pd.DatetimeIndex(closes.index).tz_localize(None).to_period("M")
    return closes.groupby(month).last().pct_change()


def fetch_total_return_closes() -> pd.Series:
    import yfinance as yf  # type: ignore[import-untyped]

    history = yf.Ticker("^SP500TR").history(start="1999-12-01", auto_adjust=False)
    closes: pd.Series = history["Close"]
    return closes
