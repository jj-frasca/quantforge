"""Countries whose houses have become cheap, held against those with a boom (ADR-565)."""

import numpy as np
import pandas as pd

from app.research.lab.bonds_on_top import OverlayLook
from app.research.lab.follow_americans import thirds_on_top

START = pd.Period("1976-02", "M")
END = pd.Period("2025-12", "M")
QUARTERS = 12
# Most countries publish a quarter within four months; six leaves room for the slow ones.
PUBLISHED = 6

REASONS = {
    "cool_houses": "A boom in house prices leaves debts that later hurt banks and spending.",
}


def scores(prices: pd.DataFrame) -> pd.DataFrame:
    """Each month's end: the fall of real house prices over three years, once published."""
    whole = pd.period_range(prices.index[0], prices.index[-1], freq="Q")
    if not whole.equals(prices.index):
        raise ValueError("quarters must be consecutive")
    fall = -np.log(prices / prices.shift(QUARTERS))
    fall.index = pd.PeriodIndex(prices.index).asfreq("M", how="end") + PUBLISHED
    months = pd.period_range(fall.index[0], fall.index[-1], freq="M")
    return fall.reindex(months).ffill(limit=2)


def look(
    market: pd.Series, bills: pd.Series, countries: pd.DataFrame, prices: pd.DataFrame
) -> OverlayLook:
    """Monthly returns in dollars, and real house prices by quarter."""
    span = pd.period_range(START, END, freq="M")
    return thirds_on_top("cool_houses", scores(prices), span, market, bills, countries)
