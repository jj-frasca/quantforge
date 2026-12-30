"""Buying closed-end funds after their rights offers, judged once (ADR-586)."""

import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.before_listing import kept
from app.research.lab.industry_batch import one_sided_p

PART = 0.25  # of the account in each fund; `kept` allows four at once
COST = 0.004  # both trades
LIMIT = 0.05
# With this idea the ledger holds 231.
IDEAS_TRIED = 231
LEAST_POINTS = 0.5
PRICES = ["paid", "value_bought", "received", "value_sold"]

REASONS = {
    "after_rights_offers": "Holders sell shares to pay for the cheap new ones, and the selling ends with the offer.",
}


class OfferResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    purchases: int
    left_out_for_lack_of_money: int
    months: int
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
    middle_discount: float
    supported: bool
    lead: bool


class OfferLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, OfferResult]


def look(offers: pd.DataFrame, start: str, end: str) -> OfferLook:
    """`offers` has the price and the asset value of a fund's share at each purchase and sale."""
    if not (offers["bought"] < offers["sold"]).all():
        raise ValueError("a purchase must come before its sale")
    if not (offers[PRICES] > 0.0).all().all():
        raise ValueError("a price or asset value is missing")
    months = pd.period_range(start, end, freq="M")
    first, last = months[0].to_timestamp(), months[-1].to_timestamp(how="end")
    usable = offers[(offers["bought"] >= first) & (offers["sold"] <= last)]
    held = kept(usable)
    at_purchase = held["paid"] / held["value_bought"]
    gross = held["received"] / held["value_sold"] / at_purchase - 1.0
    net = gross - COST
    booked = net.groupby(held["sold"].dt.to_period("M")).sum()
    points = 100.0 * PART * booked.reindex(months, fill_value=0.0)
    half = len(points) // 2
    halves = float(points.iloc[:half].mean() * 12.0), float(points.iloc[half:].mean() * 12.0)
    yearly = float(points.mean() * 12.0)
    p = one_sided_p(points)
    supported = p <= LIMIT and min(halves) > 0.0
    result = OfferResult(
        purchases=len(held),
        left_out_for_lack_of_money=len(usable) - len(held),
        months=len(months),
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
        middle_discount=float((1.0 - at_purchase).median()),
        supported=supported,
        lead=supported and p <= LIMIT / IDEAS_TRIED and yearly >= LEAST_POINTS,
    )
    return OfferLook(start=start, end=end, ideas={"after_rights_offers": result})
