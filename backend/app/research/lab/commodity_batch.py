"""One fixed batch of three ideas on slow answers to commodity prices (ADR-529)."""

import numpy as np
import pandas as pd

from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.one_look import ALPHA, END, OneLook, look_once

__all__ = ["ALPHA", "END"]

STARTS = {
    "energy_lag": pd.Period("1984-01", "M"),
    "metals_lag": pd.Period("1972-01", "M"),
    "farm_lag": pd.Period("1972-01", "M"),
}
CHANGE, WINDOW = 3, 120
MIN_INDUSTRIES = 30
REASONS = {
    "energy_lag": "Energy prices change profits for months, and investors work out slowly for whom.",
    "metals_lag": "The same, for metals and minerals.",
    "farm_lag": "The same, for food and other farm goods.",
}


def scores(industries: IndustryPanel, prices: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """The gap to the market that each industry's own past predicts from prices already published.

    A month's gap is matched with the price change that ended two months before it.
    An unchanged price ranks no industry, so the last change that was not zero is used.
    """
    if (np.diff(prices.index.asi8) != 1).any():
        raise ValueError("months must be consecutive")
    if not (prices > 0.0).all(axis=None):
        raise ValueError("prices must be above zero")
    gaps = industries.value.sub(industries.market, axis=0)
    found = {}
    for idea in REASONS:
        change = np.log(prices[idea]).diff(CHANGE)
        earlier = change.shift(2).reindex(gaps.index)
        rolling = gaps.rolling(WINDOW, min_periods=WINDOW)
        slope = rolling.cov(earlier).div(earlier.rolling(WINDOW).var(), axis=0)
        newest = change.mask(change == 0.0).ffill().shift(1)
        found[idea] = slope.mul(newest.reindex(gaps.index), axis=0)
    return found


def run_once(industries: IndustryPanel, prices: pd.DataFrame) -> OneLook:
    industries = industries.until(END)
    return look_once(
        industries, scores(industries, prices), STARTS, industries.value.columns, MIN_INDUSTRIES
    )
