"""Countries whose shares Americans buy, held against those whose shares they sell (ADR-564)."""

import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import OverlayLook, judge
from app.research.lab.countries_on_top import ROLLING_COST, SIZE

START = pd.Period("1981-01", "M")
# The Treasury ended this survey with January 2023, published in the middle of March.
END = pd.Period("2023-04", "M")
YEAR = 12
PUBLISHED = 2
# Figures are rounded to a million dollars, so a country needs this many millions of trades a year.
ENOUGH = 50.0
FEWEST = 9

REASONS = {
    "follow_americans": "Americans who buy shares abroad may know more than the other side does.",
}


def scores(bought: pd.DataFrame, sold: pd.DataFrame) -> pd.DataFrame:
    """Each month's end: net buying of a year over all trades of that year, once published."""
    whole = pd.period_range(bought.index[0], bought.index[-1], freq="M")
    if not (whole.equals(bought.index) and whole.equals(sold.index)):
        raise ValueError("months must be consecutive")
    net = (bought - sold).rolling(YEAR).sum()
    trades = (bought + sold).rolling(YEAR).sum()
    return (net / trades.where(trades >= ENOUGH)).shift(PUBLISHED, freq="M")


def positions(score: pd.DataFrame) -> pd.DataFrame:
    """Parts of the money held (+) in the highest third and owed (-) in the lowest."""
    counted = score.notna().sum(axis=1)
    if (counted < FEWEST).any():
        raise ValueError("a month has too few ranked countries")
    third = (counted / 3.0).round()
    order = score.rank(axis=1, method="first")
    most = order.gt(counted - third, axis=0).astype(float)
    least = order.le(third, axis=0).astype(float)
    return (most - least).div(2.0 * third, axis=0) * SIZE


def dollar_returns(text: str) -> pd.Series:
    """A country's market return in dollars, from the first table of its file. Missing is NaN."""
    rows = [line.split() for line in text.splitlines()]
    title = ["Value-Weight", "Dollar", "Returns"]
    first = next(i for i, row in enumerate(rows) if row[:3] == title)
    found = {}
    for row in rows[first + 3 :]:
        if len(row) < 2 or len(row[0]) != 6:
            break
        found[pd.Period(f"{row[0][:4]}-{row[0][4:]}", "M")] = float(row[1]) / 100.0
    values = pd.Series(found)
    whole = pd.period_range(values.index[0], values.index[-1], freq="M")
    return values.where(values > -0.99).reindex(whole)


def thirds_on_top(
    name: str,
    score: pd.DataFrame,
    span: pd.PeriodIndex,
    market: pd.Series,
    bills: pd.Series,
    countries: pd.DataFrame,
) -> OverlayLook:
    """Judge holding the highest third against the lowest in each month of `span`.

    Returns are monthly and in dollars. A country without a return in the month before is not ranked.
    """
    if list(countries.columns) != list(score.columns):
        raise ValueError("the countries differ")
    chosen = span - 1
    if not (
        all(span.isin(data.index).all() for data in (market, bills, countries))
        and all(chosen.isin(data.index).all() for data in (score, countries))
    ):
        raise ValueError("the data does not cover the tested months")
    held = positions(score.loc[chosen].where(countries.loc[chosen].notna()))
    held.index = span
    extra = countries.loc[span].sub(bills.loc[span], axis=0)
    if (extra.isna() & (held != 0.0)).any().any():
        raise ValueError("a held country has no return")
    traded = held.diff().abs().sum(axis=1)
    traded.iloc[0] = held.iloc[0].abs().sum()
    earned = (held * extra.fillna(0.0)).sum(axis=1)
    gap = earned - SIZE * ROLLING_COST / 12.0 - DEFAULT_COST_RATE * traded
    return judge({name: gap}, {name: held.abs().sum(axis=1)}, market, bills)


def look(
    market: pd.Series,
    bills: pd.Series,
    countries: pd.DataFrame,
    bought: pd.DataFrame,
    sold: pd.DataFrame,
) -> OverlayLook:
    span = pd.period_range(START, END, freq="M")
    score = scores(bought, sold)
    return thirds_on_top("follow_americans", score, span, market, bills, countries)
