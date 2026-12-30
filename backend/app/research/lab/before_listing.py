"""Buying new preferred shares and small bonds before their listing, judged once (ADR-585)."""

import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import one_sided_p

PART = 0.25  # of the account in each issue
MOST_HELD = 4
COST = 0.0055  # both trades: 0.5 % for the gap between buyers and sellers, and $14 in fees
FUTURES_COST = 0.003
LIMIT = 0.05
# With this idea the ledger holds 230.
IDEAS_TRIED = 230
LEAST_POINTS = 0.5

REASONS = {
    "before_listing": "Index funds and most small buyers can only buy new issues once they are listed.",
}


class ListingResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    purchases: int
    months: int
    months_with_a_sale: int
    points_a_year: float
    p_value: float
    first_half_points: float
    second_half_points: float
    since_2021_points: float
    average_gain: float
    average_gain_before_costs: float
    middle_gain: float
    share_with_a_gain: float
    worst_gain: float
    best_gain: float
    supported: bool
    lead: bool


class ListingLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, ListingResult]


def kept(issues: pd.DataFrame) -> pd.DataFrame:
    """The issues that fit in the account; a sale frees its money on the same day."""
    chosen: list[int] = []
    open_until: list[pd.Timestamp] = []
    issues = issues.sort_values(["bought", "sold"], kind="stable")
    for row in issues[["bought", "sold"]].itertuples():
        open_until = [day for day in open_until if day > row.bought]
        if len(open_until) < MOST_HELD:
            open_until.append(row.sold)
            chosen.append(row.Index)
    return issues.loc[chosen]


def _interest(bought: pd.Timestamp, sold: pd.Timestamp, bills: pd.Series) -> float:
    days = pd.date_range(bought, sold, inclusive="left").to_period("M")
    return float(sum(bills[month] / month.days_in_month for month in days))


def look(issues: pd.DataFrame, bills: pd.Series, start: str, end: str) -> ListingLook:
    """`issues` has the days and prices of each purchase and sale; `bills` are monthly returns."""
    months = pd.period_range(start, end, freq="M")
    if not months.isin(bills.index).all():
        raise ValueError("the bills do not cover the tested months")
    if not (issues["bought"] < issues["sold"]).all():
        raise ValueError("a purchase must come before its sale")
    if not (issues[["paid", "received"]] > 0.0).all().all():
        raise ValueError("a price is missing")
    first, last = months[0].to_timestamp(), months[-1].to_timestamp(how="end")
    held = kept(issues[(issues["bought"] >= first) & (issues["sold"] <= last)])
    gross = held["received"] / held["paid"] - 1.0
    days = (held["sold"] - held["bought"]).dt.days
    interest = pd.Series(
        [_interest(row.bought, row.sold, bills) for row in held.itertuples()], index=held.index
    )
    net = gross - COST - FUTURES_COST * days / 365.0 - interest
    booked = net.groupby(held["sold"].dt.to_period("M")).sum()
    points = 100.0 * PART * booked.reindex(months, fill_value=0.0)
    half = len(points) // 2
    halves = float(points.iloc[:half].mean() * 12.0), float(points.iloc[half:].mean() * 12.0)
    yearly = float(points.mean() * 12.0)
    p = one_sided_p(points)
    supported = p <= LIMIT and min(halves) > 0.0
    result = ListingResult(
        purchases=len(held),
        months=len(months),
        months_with_a_sale=len(booked),
        points_a_year=yearly,
        p_value=p,
        first_half_points=halves[0],
        second_half_points=halves[1],
        since_2021_points=float(points.loc["2021-01":].mean() * 12.0),
        average_gain=float(net.mean()),
        average_gain_before_costs=float(gross.mean()),
        middle_gain=float(net.median()),
        share_with_a_gain=float((net > 0.0).mean()),
        worst_gain=float(net.min()),
        best_gain=float(net.max()),
        supported=supported,
        lead=supported and p <= LIMIT / IDEAS_TRIED and yearly >= LEAST_POINTS,
    )
    return ListingLook(start=start, end=end, ideas={"before_listing": result})
