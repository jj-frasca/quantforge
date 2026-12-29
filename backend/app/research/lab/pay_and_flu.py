"""US shares held by what pay taxes and visits for flu show, each judged once (ADR-560, ADR-561)."""

import numpy as np
import pandas as pd

from app.research.lab.bonds_on_top import OverlayLook
from app.research.lab.moods_and_votes import days_tested, judge_days

STARTS = {"growing_pay": pd.Period("2007-05", "M"), "little_flu": pd.Period("2011-01", "M")}
WEEK = pd.Timedelta(days=7)
YEAR = 52 * WEEK
QUARTER_DAYS = 91
YEARS = 5
# Friday's taxes are published on Monday at the close; a week's flu visits, on the Friday after it.
TAX_DELAY = pd.Timedelta(days=4)
FLU_DELAY = pd.Timedelta(days=9)

REASONS = {
    "growing_pay": "Taxes held back from pay show incomes before the official figures do.",
    "little_flu": "Investors who are ill trade less and shy away from risk.",
}


def growing_pay(taxes: pd.Series) -> pd.Series:
    """Whether 13 weeks of taxes grew faster over a year than they did 13 weeks before.

    `taxes` has a figure for each business day. Each row stands on the day it can be traded on.
    """
    daily = taxes.resample("D").sum()
    total = daily.rolling(QUARTER_DAYS).sum()
    fridays = total[total.index.dayofweek == 4]
    growth = np.log(fridays / fridays.shift(52))
    change = (growth - growth.shift(13)).dropna()
    return pd.Series(change.to_numpy() > 0.0, index=change.index + TAX_DELAY)


def little_flu(visits: pd.Series) -> pd.Series:
    """Whether fewer people than usual saw a doctor for flu. `visits` has a figure each Saturday."""
    usual = sum(visits.shift(52 * year) for year in range(1, YEARS + 1)) / YEARS
    gap = (visits - usual).dropna()
    return pd.Series(gap.to_numpy() <= 0.0, index=gap.index + FLU_DELAY)


def positions(days: pd.DatetimeIndex, good: pd.Series) -> pd.Series:
    """The part of the money in shares over each day: 1.5 if the last figure was good, else 0.5.

    A figure is used from the first close on or after its day, so it counts from the day after that.
    """
    place = pd.DatetimeIndex(good.index).searchsorted(days[:-1], side="right") - 1
    if place[0] < 0 or (days[:-1] - good.index[place]).max() > 2 * WEEK:
        raise ValueError("a day has no recent figure")
    return pd.Series(np.where(good.to_numpy()[place], 1.5, 0.5), index=days[1:])


def look(idea: str, market: pd.Series, bills: pd.Series, good: pd.Series) -> OverlayLook:
    """`market` and `bills` are daily total returns."""
    days = days_tested(market, STARTS[idea])
    before = pd.DatetimeIndex(market.loc[: days[0]].index)[-2:]
    whole = before.union(days)
    return judge_days(pd.DataFrame({idea: positions(whole, good)}), market, bills)
