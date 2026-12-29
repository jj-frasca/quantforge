"""Ten-year notes of four countries in each month's last five days, judged once (ADR-544)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.month_end_notes import LAST_DAYS, TRADE_COST

COUNTRIES = ("UK", "Germany", "Japan", "Canada")
START = pd.Period("1990-01", "M")
LEAST_COUNTRIES = 3
LEAST_DAYS = 14

REASONS = {
    "month_end_abroad": "Index funds outside the US must also buy longer bonds at each month's end.",
}


class AbroadLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    yearly_by_country: dict[str, float]
    yearly_always_by_country: dict[str, float]
    yearly_from_timing: float
    yearly_since_2019: float
    holds_up: bool


def _earned(before: pd.DataFrame, after: pd.DataFrame, years: pd.Series) -> pd.Series:
    """A ten-year zero-coupon note's return less borrowing at the one-year yield.

    Yields are continuously compounded, in percent. ADR-537 says why the one-year yield stands for
    bills plus the borrowing charge.
    """
    later = after["ten_year"] + (after["nine_year"] - after["ten_year"]) * years
    note = (10.0 * before["ten_year"] - (10.0 - years) * later) / 100.0
    return np.expm1(note) - np.expm1(before["one_year"] / 100.0 * years)


def country_months(yields: pd.DataFrame) -> pd.DataFrame:
    """Each month's gain in its last days, the gain if always held, and the part of it held."""
    if not yields.index.is_monotonic_increasing:
        raise ValueError("the days are not in order of time")
    days = pd.DatetimeIndex(yields.index)
    table = yields.assign(day=days).set_axis(days.to_period("M"), axis=0)
    months = table.groupby(level=0)
    span = pd.period_range(table.index[0], table.index[-1], freq="M")
    if not (months.size().reindex(span).fillna(0) >= min(LEAST_DAYS, len(table))).all():
        raise ValueError("a month has too few days")
    end, start = months.last(), months.nth(-LAST_DAYS - 1)
    earlier = end.shift(1)
    week = (end["day"] - start["day"]).dt.days / 365.25
    month = (end["day"] - earlier["day"]).dt.days / 365.25
    return pd.DataFrame(
        {
            "gap": _earned(start, end, week) - 2.0 * TRADE_COST,
            "always": _earned(earlier, end, month),
            "part": week / month,
        }
    )


def together(found: dict[str, pd.DataFrame], column: str) -> pd.Series:
    """The equal-weighted average of the countries that have data in a month."""
    return pd.DataFrame({name: months[column] for name, months in found.items()}).mean(axis=1)


def summary(
    idea: str, found: dict[str, pd.DataFrame], market: pd.Series, bills: pd.Series, least: int
) -> AbroadLook:
    """The whole rule: ADR-535's test, `least` countries that gain, and a gain from the timing."""
    gap, part = together(found, "gap"), together(found, "part")
    result = judge({idea: gap}, {idea: part}, market, bills)
    by_country = {name: float(months["gap"].mean() * 12.0) for name, months in found.items()}
    timing = float((gap - part.mean() * together(found, "always")).mean() * 12.0)
    return AbroadLook(
        look=result,
        yearly_by_country=by_country,
        yearly_always_by_country={
            name: float(months["always"].mean() * 12.0) for name, months in found.items()
        },
        yearly_from_timing=timing,
        yearly_since_2019=float(gap.loc["2019-01":].mean() * 12.0),
        holds_up=result.ideas[idea].supported
        and sum(gain > 0.0 for gain in by_country.values()) >= least
        and timing > 0.0,
    )


def look(market: pd.Series, bills: pd.Series, yields: dict[str, pd.DataFrame]) -> AbroadLook:
    """`market` and `bills` are monthly total returns of the US."""
    if tuple(yields) != COUNTRIES:
        raise ValueError("the countries differ from the plan")
    found = {name: country_months(table).loc[START:END].dropna() for name, table in yields.items()}
    if min(months.index[0] for months in found.values()) > START:
        raise ValueError("no country has data at the start")
    if any(months.index[-1] != END for months in found.values()) or market.index[-1] < END:
        raise ValueError("the data ends too early")
    return summary("month_end_abroad", found, market, bills, LEAST_COUNTRIES)
