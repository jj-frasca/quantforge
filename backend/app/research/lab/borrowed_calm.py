"""Calm large companies, held with borrowed money up to the market's risk (ADR-557)."""

import pandas as pd

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.style_batch import TRADING_COST, Holding, StylePanel, hold
from app.research.lab.timing_batch import BORROWING_SPREAD

START = pd.Period("2000-01", "M")
HISTORY = 36
MOST = 2.0

REASONS = {
    "borrowed_calm": "Many investors may not borrow, so they pay too much for shares that swing a lot.",
    "borrowed_low_beta": "The same, for shares that move most with the market.",
}

GROUPS = {"borrowed_calm": "risk", "borrowed_low_beta": "beta"}


def sizes(gross: pd.Series, market: pd.Series, bills: pd.Series) -> pd.Series:
    """How much of the group to hold in each month, so that it moves as much as the market.

    One over its beta in the 36 months before, never below 1 or above 2.
    """
    plain, group = market - bills, gross - bills
    beta = group.rolling(HISTORY).cov(plain) / plain.rolling(HISTORY).var()
    return (1.0 / beta).clip(1.0, MOST).where(beta > 0.0, MOST).where(beta.notna()).shift(1)


def net_gain(held: Holding, size: pd.Series, market: pd.Series, bills: pd.Series) -> pd.Series:
    """Each month's gain over the market, after borrowing and trading costs."""
    borrowed = (size - 1.0) * (bills + BORROWING_SPREAD / 12.0)
    traded = 2.0 * size * held.turnover + size.diff().abs().fillna(size)
    return size * held.gross - borrowed - TRADING_COST * traded - market


def look(panel: StylePanel, bills: pd.Series) -> OverlayLook:
    """`panel` holds large companies in five groups by risk and by beta."""
    span = pd.period_range(START, END, freq="M")
    early = START - HISTORY
    if (
        panel.returns.index[0] > early
        or not span.isin(panel.returns.index).all()
        or not span.isin(bills.index).all()
    ):
        raise ValueError("the data does not cover the tested months")
    cash = bills.reindex(panel.returns.index)
    gaps, parts = {}, {}
    for idea, sort in GROUPS.items():
        held = hold(panel, sort, (1,))
        size = sizes(held.gross, panel.market, cash).loc[span]
        cut = Holding(held.gross.loc[span], held.turnover.loc[span])
        gaps[idea] = net_gain(cut, size, panel.market.loc[span], cash.loc[span])
        parts[idea] = size
    return judge(gaps, parts, panel.market.loc[span], bills)
