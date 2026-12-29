"""More US shares while the Federal Reserve adds money to banks, judged once (ADR-556)."""

import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

START = pd.Period("2009-01", "M")
WEEKS = 13
# Wednesday's figures come out on Thursday afternoon, or on Friday after a holiday.
DELAY = pd.Timedelta(days=3)

REASONS = {
    "money_added": "Money that the Federal Reserve and the Treasury add to banks ends up in shares.",
}


def positions(fed: pd.DataFrame, months: pd.PeriodIndex) -> pd.Series:
    """The part of the money in shares chosen at each month's end: 1.5 after a rise, else 0.5.

    `fed` has a row for each Wednesday: all assets, less the Treasury's account and other repos.
    """
    if not (pd.Series(fed.index).diff().iloc[1:] == pd.Timedelta(days=7)).all():
        raise ValueError("a week is missing")
    money = fed["assets"] - fed["treasury"] - fed["repos"]
    change = money.diff(WEEKS).dropna()
    change.index = change.index + DELAY
    known = change.groupby(pd.DatetimeIndex(change.index).to_period("M")).last().reindex(months)
    return (0.5 + (known > 0.0).astype(float)).where(known.notna())


def look(market: pd.Series, bills: pd.Series, fed: pd.DataFrame) -> OverlayLook:
    """`market` and `bills` are monthly total returns."""
    span = pd.period_range(START, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills)):
        raise ValueError("the data does not cover the tested months")
    part = positions(fed, span - 1).set_axis(span)
    if part.isna().any():
        raise ValueError("a month has no figure from the Federal Reserve")
    excess = (market - bills).loc[span]
    traded = part.diff().abs().fillna((part - 1.0).abs())
    borrowed = (part - 1.0).clip(lower=0.0) * BORROWING_SPREAD / 12.0
    gap = (part - 1.0) * excess - borrowed - DEFAULT_COST_RATE * traded
    return judge({"money_added": gap}, {"money_added": part}, market, bills)
