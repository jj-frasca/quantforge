"""Countries with more news of war than usual, held against those with less (ADR-554)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import OverlayLook, judge
from app.research.lab.countries_on_top import END, ROLLING_COST, SIZE

START = pd.Period("1991-03", "M")
YEAR = 12
BEFORE = 60
# A month's articles are counted early in the next month, so a choice at a month's end uses the
# month before it.
LAG = 1

REASONS = {
    "countries_in_danger": "Shares of a country that is in the news for danger must pay more to be held.",
}


def positions(danger: pd.DataFrame) -> pd.DataFrame:
    """Parts of the money held (+) or owed (-), chosen at each month's end.

    The score is the average count of the last year over the average of the five years before it.
    """
    year = danger.rolling(YEAR).mean()
    usual = danger.rolling(BEFORE).mean().shift(YEAR)
    score = (year / usual).shift(LAG)
    if np.isinf(score.to_numpy()).any():
        raise ValueError("a country was never in the news")
    counted = score.notna().sum(axis=1)
    third = (counted / 3.0).round()
    order = score.rank(axis=1, method="first")
    most = order.gt(counted - third, axis=0).astype(float)
    least = order.le(third, axis=0).astype(float)
    return (most - least).div(2.0 * third.replace(0.0, np.nan), axis=0) * SIZE


def look(
    market: pd.Series, bills: pd.Series, countries: pd.DataFrame, danger: pd.DataFrame
) -> OverlayLook:
    """Monthly returns in dollars; `danger` has a count for each country and month."""
    span = pd.period_range(START - 1, END, freq="M")
    if list(countries.columns) != list(danger.columns):
        raise ValueError("the countries differ")
    if countries.reindex(span).isna().any().any() or not (
        span.isin(market.index).all() and span.isin(bills.index).all()
    ):
        raise ValueError("the data does not cover the tested months")
    parts = positions(danger).reindex(span)
    if parts.isna().any().any():
        raise ValueError("a month has no count of news")
    extra = countries.sub(bills.reindex(countries.index), axis=0).loc[START:END]
    before = parts.shift(1).loc[START:END]
    traded = before.diff().abs().sum(axis=1)
    traded.iloc[0] = before.iloc[0].abs().sum()
    gap = (before * extra).sum(axis=1) - SIZE * ROLLING_COST / 12.0 - DEFAULT_COST_RATE * traded
    name = "countries_in_danger"
    return judge({name: gap}, {name: before.sum(axis=1)}, market, bills)
