"""Ten-year notes owed before and held after each ten-year auction, judged once (ADR-548)."""

from collections.abc import Sequence

import numpy as np
import pandas as pd

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.month_end_notes import TRADE_COST
from app.research.lab.timing_batch import BORROWING_SPREAD

START = pd.Period("2011-01", "M")
WINDOW = 5

REASONS = {
    "notes_around_auctions": "Dealers make room for new notes before an auction and sell them after.",
}


def positions(days: pd.DatetimeIndex, auctions: Sequence[pd.Timestamp]) -> pd.Series:
    """The part of the money held in notes over each day, from the close before to its close.

    Owed (-1) for the five trading days up to an auction, held (+1) for the five after it.
    """
    held = np.zeros(len(days))
    for auction in auctions:
        place = int(days.get_indexer([auction])[0])
        if place < 0:
            raise ValueError(f"{auction.date()}: no price on the day of an auction")
        before, after = slice(max(place - WINDOW + 1, 0), place + 1), slice(place + 1, place + 6)
        if held[before].any() or held[after].any():
            raise ValueError(f"{auction.date()}: two auctions are too close")
        held[before], held[after] = -1.0, 1.0
    return pd.Series(held, index=days)


def daily_gains(level: pd.Series, bills: pd.Series, held: pd.Series) -> pd.Series:
    """Each day's gain on top, after bills, the borrowing charge and trading costs."""
    days = pd.DatetimeIndex(level.index)
    month = days.to_period("M")
    in_month = pd.Series(1.0, index=days).groupby(month).transform("sum").to_numpy()
    bill = bills.reindex(month).to_numpy() / in_month
    gain = held * (level.pct_change() - bill)
    charge = held.abs() * BORROWING_SPREAD / 252.0
    # A position for a day is taken at the close before it.
    return gain - charge - TRADE_COST * held.diff().abs().fillna(held.abs())


def look(
    market: pd.Series, bills: pd.Series, level: pd.Series, auctions: Sequence[pd.Timestamp]
) -> OverlayLook:
    """`market` and `bills` are monthly total returns; `level` is the fund's daily close."""
    span = pd.period_range(START, END, freq="M")
    counted = pd.PeriodIndex(auctions, freq="M")
    if not counted.is_monotonic_increasing or not span.isin(counted).all():
        raise ValueError("a month has no auction")
    if pd.PeriodIndex(level.index, freq="M")[0] >= START:
        raise ValueError("the prices start too late")
    held = positions(pd.DatetimeIndex(level.index), auctions)
    gains = daily_gains(level, bills, held)
    month = pd.DatetimeIndex(level.index).to_period("M")
    gap = gains.groupby(month).sum().reindex(span)
    if gap.isna().any() or not all(span.isin(data.index).all() for data in (market, bills)):
        raise ValueError("the data does not cover the tested months")
    part = held.abs().groupby(month).mean().reindex(span)
    name = "notes_around_auctions"
    return judge({name: gap}, {name: part}, market, bills)
