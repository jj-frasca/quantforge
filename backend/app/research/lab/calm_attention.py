"""US shares held after weeks in which fewer people read about economics, judged once (ADR-559)."""

import numpy as np
import pandas as pd

from app.research.lab.bonds_on_top import OverlayLook
from app.research.lab.moods_and_votes import days_tested, judge_days

START = pd.Period("2015-09", "M")
WEEKS = 3

REASONS = {
    "calm_attention": "People look things up when they worry, and sell some time after that.",
}


def rises(views: pd.DataFrame) -> pd.Series:
    """The middle page's views in a week against its own three weeks before, in logs."""
    usual = views.rolling(WEEKS).mean().shift(1)
    return pd.Series(np.log(views / usual).median(axis=1).iloc[WEEKS:])


def positions(days: pd.DatetimeIndex, views: pd.DataFrame) -> pd.DataFrame:
    """The part of the money in shares over each day: 1.5 after a fall in views, 0.5 after a rise.

    A week ends on Sunday. The trade is at the close of the first trading day after it. `days` must
    start with the first trading day of a week.
    """
    rise = rises(views)
    week = pd.DatetimeIndex(days.to_period("W").start_time)
    opening = np.concatenate([[True], week[1:] != week[:-1]])
    behind = pd.to_timedelta(np.where(opening, 14, 7), unit="D")
    known = rise.reindex(week - behind)
    if known.isna().any():
        raise ValueError("a week has no views")
    part = np.where(known.to_numpy() > 0.0, 0.5, 1.5)
    return pd.DataFrame({"calm_attention": part}, index=days)


def look(market: pd.Series, bills: pd.Series, views: pd.DataFrame) -> OverlayLook:
    """`market` and `bills` are daily total returns; `views` has one row for each Monday's week."""
    days = days_tested(market, START)
    # The first test week may have begun before the first tested day.
    whole = pd.DatetimeIndex(market.loc[days[0] - pd.Timedelta(days=days[0].weekday()) :].index)
    whole = whole[whole <= days[-1]]
    return judge_days(positions(whole, views).loc[days], market, bills)
