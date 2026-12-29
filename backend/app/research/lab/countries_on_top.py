"""Three ideas that hold other countries' shares on top of US shares, judged once (ADR-546)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import OverlayLook, judge

START = pd.Period("1976-02", "M")
END = pd.Period("2025-12", "M")
ROLLING_COST = 0.002

# All positions together are worth half of the money.
SIZE = 0.5

REASONS = {
    "strong_countries": "News about a whole country reaches its share prices over many months.",
    "countries_in_trend": "Investors follow rises and falls of a market for months.",
    "us_leads": "News from the US reaches other markets with a delay.",
}


def month_before_last_day(daily: pd.Series) -> pd.Series:
    """The US return of each month without its last day, when other markets close first."""
    months = pd.DatetimeIndex(daily.index).to_period("M")
    early = daily[np.append(months[1:] == months[:-1], False)]
    grouped = np.log1p(early).groupby(pd.DatetimeIndex(early.index).to_period("M")).sum()
    return pd.Series(np.expm1(grouped))


def positions(
    countries: pd.DataFrame, bills: pd.Series, us_month: pd.Series
) -> dict[str, pd.DataFrame]:
    """Parts of the money held (+) or owed (-) in each country, chosen at each month's end."""
    steps = np.log1p(countries)
    strength = steps.shift(1).rolling(11).sum()
    year = steps.sub(np.log1p(bills.reindex(steps.index)), axis=0).rolling(12).sum()
    counted = strength.notna().sum(axis=1)
    third = (counted / 3.0).round()
    order = strength.rank(axis=1, method="first")
    strong = order.gt(counted - third, axis=0).astype(float)
    weak = order.le(third, axis=0).astype(float)
    trend = pd.DataFrame(
        np.where(year > 0.0, 1.0, -1.0), index=year.index, columns=year.columns
    ).where(year.notna())
    live = countries.notna().astype(float)
    sign = pd.Series(np.where(us_month > 0.0, 1.0, -1.0), index=us_month.index).reindex(live.index)
    return {
        "strong_countries": (strong - weak).div(2.0 * third.replace(0.0, np.nan), axis=0) * SIZE,
        "countries_in_trend": trend.div(trend.notna().sum(axis=1).replace(0, np.nan), axis=0)
        * SIZE,
        "us_leads": live.div(live.sum(axis=1), axis=0).mul(sign, axis=0) * SIZE,
    }


def look(
    market: pd.Series, bills: pd.Series, countries: pd.DataFrame, us_month: pd.Series
) -> OverlayLook:
    """Monthly returns in dollars; `us_month` comes from `month_before_last_day`."""
    span = pd.period_range(START - 13, END, freq="M")
    if not all(span.isin(data.dropna(how="all").index).all() for data in (countries, us_month)):
        raise ValueError("the data does not cover the tested months")
    extra = countries.sub(bills.reindex(countries.index), axis=0).loc[START:END]
    gaps, held = {}, {}
    for idea, chosen in positions(countries, bills, us_month).items():
        parts = chosen.fillna(0.0)
        before = parts.shift(1).loc[START:END]
        if before.eq(0.0).all(axis=1).any():
            raise ValueError(f"{idea}: a month has no country")
        if (before.ne(0.0) & extra.isna()).any().any():
            raise ValueError(f"{idea}: a chosen country has no return")
        traded = parts.diff().abs().sum(axis=1).shift(1).loc[START:END]
        gaps[idea] = (
            (before * extra).sum(axis=1) - SIZE * ROLLING_COST / 12.0 - DEFAULT_COST_RATE * traded
        )
        held[idea] = before.sum(axis=1)
    return judge(gaps, held, market, bills)
