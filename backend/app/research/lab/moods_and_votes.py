"""Three ideas on moods and on Congress, on daily US shares, judged once (ADR-558)."""

import math

import pandas as pd

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.month_end_notes import TRADE_COST
from app.research.lab.timing_batch import BORROWING_SPREAD

START = pd.Period("2005-01", "M")
MOON_DAYS = 7
STORM = 30
# A storm is known at the close after it, so the days two to seven after it count.
STORM_DAYS = range(2, 8)

REASONS = {
    "new_moon": "If a full moon lowers moods, investors pay less for shares around it.",
    "quiet_field": "Magnetic storms may lower moods, and people blame the economy for it.",
    "congress_away": "Shares may gain when nobody can pass a law that hurts companies.",
}


def full_moons(first: pd.Timestamp, last: pd.Timestamp) -> list[pd.Timestamp]:
    """Days (UTC) of full moons, by the main terms of Meeus, Astronomical Algorithms, chapter 49."""
    found: list[pd.Timestamp] = []
    month = math.floor((first.year - 2000) * 12.3685) - 1.5
    while not found or found[-1] <= last:
        month += 1.0
        era = month / 1236.85
        sun = math.radians(2.5534 + 29.10535670 * month)
        moon = math.radians(201.5643 + 385.81693528 * month)
        node = math.radians(160.7108 + 390.67050284 * month)
        shape = 1.0 - 0.002516 * era
        julian = (
            2451550.09766
            + 29.530588861 * month
            + 0.00015437 * era**2
            - 0.40614 * math.sin(moon)
            + 0.17302 * shape * math.sin(sun)
            + 0.01614 * math.sin(2.0 * moon)
            + 0.01043 * math.sin(2.0 * node)
            + 0.00734 * shape * math.sin(moon - sun)
            - 0.00515 * shape * math.sin(moon + sun)
        )
        found.append(pd.Timestamp("2000-01-01 12:00") + pd.Timedelta(days=julian - 2451545.0))
    return [moment.normalize() for moment in found if first <= moment.normalize() <= last]


def positions(days: pd.DatetimeIndex, field: pd.Series, votes: pd.DatetimeIndex) -> pd.DataFrame:
    """The part of the money in shares over each day: 1.5 in the good days, 0.5 in the others.

    `field` is the daily Ap figure of the earth's magnetic field; `votes` are days of Senate votes.
    """
    week = pd.Timedelta(days=MOON_DAYS)
    near = {
        moon + pd.Timedelta(days=step)
        for moon in full_moons(days[0] - 2 * week, days[-1] + 2 * week)
        for step in range(-MOON_DAYS, MOON_DAYS + 1)
    }
    stormy = {
        storm + pd.Timedelta(days=step)
        for storm in field.index[field >= STORM]
        for step in STORM_DAYS
    }
    good = {
        "new_moon": ~days.isin(sorted(near)),
        "quiet_field": ~days.isin(sorted(stormy)),
        "congress_away": ~days.to_period("W").isin(votes.to_period("W")),
    }
    return pd.DataFrame(good, index=days).astype(float) + 0.5


def monthly_gain(part: pd.Series, extra: pd.Series) -> pd.Series:
    """What a daily part of the money in shares adds to holding them, after costs, by month."""
    traded = part.diff().abs().fillna((part - 1.0).abs())
    borrowed = (part - 1.0).clip(lower=0.0) * BORROWING_SPREAD / 252.0
    gain = (part - 1.0) * extra - borrowed - TRADE_COST * traded
    return gain.groupby(pd.DatetimeIndex(gain.index).to_period("M")).sum()


def by_month(daily: pd.Series) -> pd.Series:
    growth = (1.0 + daily).groupby(pd.DatetimeIndex(daily.index).to_period("M")).prod()
    return growth - 1.0


def judge_days(parts: pd.DataFrame, market: pd.Series, bills: pd.Series) -> OverlayLook:
    """`market` and `bills` are daily total returns that cover the days of `parts`."""
    market, bills = market.loc[parts.index], bills.loc[parts.index]
    gaps, held = {}, {}
    for idea, part in parts.items():
        gaps[str(idea)] = monthly_gain(part, market - bills)
        held[str(idea)] = part.groupby(pd.DatetimeIndex(part.index).to_period("M")).mean()
    return judge(gaps, held, by_month(market), by_month(bills))


def days_tested(market: pd.Series, start: pd.Period) -> pd.DatetimeIndex:
    days = pd.DatetimeIndex(market.loc[start.start_time : END.end_time].index)
    if not pd.period_range(start, END, freq="M").isin(days.to_period("M")).all():
        raise ValueError("the returns do not cover the tested months")
    return days


def look(
    market: pd.Series, bills: pd.Series, field: pd.Series, votes: pd.DatetimeIndex
) -> OverlayLook:
    """`market` and `bills` are daily total returns."""
    days = days_tested(market, START)
    needed = pd.date_range(days[0] - pd.Timedelta(days=STORM_DAYS[-1]), days[-1], freq="D")
    if not needed.isin(field.index).all():
        raise ValueError("a day has no figure for the magnetic field")
    if votes.min() > days[0] + pd.Timedelta(days=7) or votes.max() < days[-1]:
        raise ValueError("the votes do not cover the tested days")
    return judge_days(positions(days, field, votes), market, bills)
