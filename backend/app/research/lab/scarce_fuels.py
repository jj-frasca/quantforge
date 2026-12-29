"""Fuels held when their stocks are low and owed when they are high, judged once (ADR-555)."""

import numpy as np
import pandas as pd

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

START = pd.Period("2011-01", "M")
FUELS = ("oil", "gasoline", "gas")
SIZE = 0.5
TRADE_COST = 0.002
LENDING_FEE = 0.03
YEARS = 5
# A week's stocks are published within six days; a month's, at the end of the second month after it.
WEEK_DELAY = pd.Timedelta(days=7)
MONTH_DELAY = 3

REASONS = {
    "scarce_fuels": "When stocks are low, holders of a fuel ask more pay for the risk of its price.",
}


def _weekly_gap(stock: pd.Series) -> pd.Series:
    """Each week's stock over its average in the same week of the five years before, in logs."""
    usual = sum(stock.shift(52 * year) for year in range(1, YEARS + 1)) / YEARS
    return pd.Series(np.log(stock / usual))


def gaps_from_usual(stocks: dict[str, pd.Series], months: pd.PeriodIndex) -> pd.DataFrame:
    """What was known at each month's end. Gas uses monthly stocks until the weekly ones suffice."""
    found = {}
    for fuel in FUELS:
        weekly = _weekly_gap(stocks[fuel]).dropna()
        weekly.index = weekly.index + WEEK_DELAY
        known = weekly.groupby(pd.DatetimeIndex(weekly.index).to_period("M")).last()
        found[fuel] = known.reindex(months)
    slow = stocks["gas_monthly"]
    usual = sum(slow.shift(12 * year) for year in range(1, YEARS + 1)) / YEARS
    monthly = pd.Series(np.log(slow / usual)).shift(MONTH_DELAY)
    found["gas"] = found["gas"].fillna(monthly.reindex(months))
    return pd.DataFrame(found)


def look(
    market: pd.Series, bills: pd.Series, stocks: dict[str, pd.Series], funds: pd.DataFrame
) -> OverlayLook:
    """`market`, `bills` and `funds` are monthly total returns."""
    span = pd.period_range(START, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, funds)):
        raise ValueError("the data does not cover the tested months")
    known = gaps_from_usual(stocks, pd.period_range(START - 1, END - 1, freq="M"))
    if known.isna().any().any():
        raise ValueError("a month has no figure for stocks")
    part = -np.sign(known) * SIZE / len(FUELS)
    part.index = part.index + 1
    traded = part.diff().abs()
    traded.iloc[0] = part.iloc[0].abs()
    charge = part.abs() * BORROWING_SPREAD + part.clip(upper=0.0).abs() * LENDING_FEE
    extra = funds.loc[span, list(FUELS)].sub(bills.loc[span], axis=0)
    gap = (part * extra - charge / 12.0 - TRADE_COST * traded).sum(axis=1)
    name = "scarce_fuels"
    return judge({name: gap}, {name: part.sum(axis=1)}, market, bills)
