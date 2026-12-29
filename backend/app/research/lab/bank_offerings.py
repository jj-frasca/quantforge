"""An outsider's orders in savings banks' first share offerings, judged once (ADR-577)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import one_sided_p

ACCOUNT = 100_000.0
MOST_A_MONTH = 100_000.0
LEAVE = 25  # trading days between the order and the first trading day
SALE_COST = 0.005
MARKET_COST = 0.001
LIMIT = 0.05
# With this idea the ledger holds 222.
IDEAS_TRIED = 222
LEAST_POINTS = 0.5

REASONS = {
    "bank_offerings": "Savings banks sell their first shares cheaply, and few people order.",
}


class BankOfferingResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    offerings: int
    unknown: int
    without_close: int
    open: int
    closed: int
    months: int
    average_open_gain: float
    middle_open_gain: float
    worst_open_gain: float
    share_above_zero: float
    average_closed_gain: float
    dollars_a_year: float
    points_a_year: float
    p_vs_market: float
    first_half_points: float
    second_half_points: float
    since_2021_points: float
    supported: bool
    lead: bool


class BankOfferingLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, BankOfferingResult]


def gains(table: pd.DataFrame, market: pd.Series) -> pd.DataFrame:
    """Dollars gained over the market by each order whose result is known."""
    is_open = table["outcome"] == "open"
    known = (table["outcome"] == "closed") | (is_open & table["close"].notna())
    held = table[known].sort_values(["first_day", "ticker"], ignore_index=True)
    is_open = held["outcome"] == "open"
    month = held["first_day"].dt.to_period("M")
    wanted = held["most"].astype(float)
    amount = wanted * (MOST_A_MONTH / wanted.groupby(month).transform("sum")).clip(upper=1.0)
    grown = (1.0 + market).cumprod().to_numpy()
    first = market.index.searchsorted(held["first_day"])
    back = market.index.searchsorted(held["close_day"].where(is_open, held["first_day"]))
    missed = grown[back] / grown[first - LEAVE] - 1.0
    kept = (held["close"] / held["price"] * (1.0 - SALE_COST) - 1.0).where(is_open, 0.0)
    gain = kept - MARKET_COST - missed
    return held.assign(month=month, amount=amount, gain=gain, dollars=gain * amount)


def look(table: pd.DataFrame, market: pd.Series, start: str, end: str) -> BankOfferingLook:
    span = pd.period_range(start, end, freq="M")
    table = table[table["first_day"].dt.to_period("M").isin(span)]
    found = gains(table, market)
    is_open = found["outcome"] == "open"
    gain = found.loc[is_open, "gain"]
    points = found.groupby("month")["dollars"].sum().reindex(span, fill_value=0.0)
    points = 100.0 * points / ACCOUNT
    half = len(points) // 2
    halves = float(points.iloc[:half].mean() * 12.0), float(points.iloc[half:].mean() * 12.0)
    yearly = float(points.mean() * 12.0)
    p = one_sided_p(points)
    supported = p <= LIMIT and min(halves) > 0.0
    closed = found.loc[~is_open, "gain"]
    unpriced = (table["outcome"] == "open") & table["close"].isna()
    result = BankOfferingResult(
        offerings=len(table),
        unknown=int((table["outcome"] == "unknown").sum()),
        without_close=int(unpriced.sum()),
        open=int(is_open.sum()),
        closed=int((~is_open).sum()),
        months=len(points),
        average_open_gain=float(gain.mean()),
        middle_open_gain=float(gain.median()),
        worst_open_gain=float(gain.min()),
        share_above_zero=float((gain > 0.0).mean()),
        average_closed_gain=float(closed.mean()) if len(closed) else 0.0,
        dollars_a_year=yearly * ACCOUNT / 100.0,
        points_a_year=yearly,
        p_vs_market=p,
        first_half_points=halves[0],
        second_half_points=halves[1],
        since_2021_points=float(np.nan_to_num(points.loc[pd.Period("2021-01", "M") :].mean()) * 12),
        supported=supported,
        lead=supported and p <= LIMIT / IDEAS_TRIED and yearly >= LEAST_POINTS,
    )
    return BankOfferingLook(start=start, end=end, ideas={"bank_offerings": result})
