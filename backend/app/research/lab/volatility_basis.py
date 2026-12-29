"""Futures on expected swings, owed while near ones are the cheaper, judged once (ADR-550)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

START = pd.Period("2012-01", "M")
SIZE = 0.10
BETA_DAYS = 60
FUND_COST = 0.001
SHARES_COST = 0.0002
LENDING_FEE = 0.03

REASONS = {
    "volatility_basis": "Buyers of insurance overpay for futures on expected swings while markets are calm.",
}


class VolatilityLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    yearly_without_hedge: float
    worst_day: float
    worst_day_on: str


def positions(table: pd.DataFrame) -> pd.DataFrame:
    """The parts of the money in the fund and in shares over each day, from close to close.

    The signal and the hedge use closes up to two days before, so that the trade is at a close
    after both are known.
    """
    daily = table[["fund", "shares"]].pct_change(fill_method=None)
    side = pd.Series(np.where(table["near"] < table["far"], -SIZE, SIZE), index=table.index)
    beta = (
        daily["fund"].rolling(BETA_DAYS).cov(daily["shares"])
        / daily["shares"].rolling(BETA_DAYS).var()
    )
    return pd.DataFrame({"fund": side, "shares": -side * beta}).shift(2)


def daily_gains(table: pd.DataFrame, bills: pd.Series, held: pd.DataFrame) -> pd.DataFrame:
    """Each day's gain on top, by part, after bills, charges and trading costs.

    Both parts go back to their target at every close, and that trade is paid for.
    """
    days = pd.DatetimeIndex(table.index)
    month = days.to_period("M")
    in_month = pd.Series(1.0, index=days).groupby(month).transform("sum").to_numpy()
    bill = pd.Series(bills.reindex(month).to_numpy() / in_month, index=days)
    daily = table[["fund", "shares"]].pct_change(fill_method=None)
    drifted = (held * (1.0 + daily)).shift(1).fillna(0.0)
    charge = held.abs() * BORROWING_SPREAD / 252.0
    charge["fund"] += held["fund"].clip(upper=0.0).abs() * LENDING_FEE / 252.0
    trades = (held - drifted).abs() * pd.Series({"fund": FUND_COST, "shares": SHARES_COST})
    return held * daily.sub(bill, axis=0) - charge - trades


def look(market: pd.Series, bills: pd.Series, table: pd.DataFrame) -> VolatilityLook:
    """`market` and `bills` are monthly total returns; `table` holds daily closes."""
    if not table.index.is_monotonic_increasing or table.isna().any().any():
        raise ValueError("the days are out of order or a price is missing")
    span = pd.period_range(START, END, freq="M")
    days = pd.DatetimeIndex(table.index)
    counts = pd.Series(1, index=days.to_period("M")).groupby(level=0).sum().reindex(span)
    if not (counts >= 18).all() or not all(span.isin(data.index).all() for data in (market, bills)):
        raise ValueError("the data does not cover the tested months")
    inside = pd.Series(days.to_period("M").isin(span), index=days)
    held = positions(table)
    if held[inside].isna().any().any():
        raise ValueError("the prices start too late")
    held = held.where(inside, 0.0)
    gains = daily_gains(table, bills, held)[inside]
    month = pd.DatetimeIndex(gains.index).to_period("M")
    total = gains.sum(axis=1)
    name = "volatility_basis"
    gap = total.groupby(month).sum()
    part = held["fund"][inside].groupby(month).mean()
    return VolatilityLook(
        look=judge({name: gap}, {name: part}, market, bills),
        yearly_without_hedge=float(gains["fund"].groupby(month).sum().mean() * 12.0),
        worst_day=float(total.min()),
        worst_day_on=str(pd.Timestamp(total.idxmin()).date()),
    )
