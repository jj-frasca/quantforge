"""Fewer than 100 shares exchanged for a subsidiary's at a discount, judged once (ADR-581)."""

import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.odd_lots import clustered_p

SHARES = 99
BUY_BEFORE = 6  # trading days before the expiry, so that the shares are delivered in time
SELL_AFTER = 5  # trading days after the final expiry
WAIT = 5
COST = 0.001
FEE = 38.0
ACCOUNT = 100_000.0
LIMIT = 0.05
# With this idea the ledger holds 226.
IDEAS_TRIED = 226
LEAST_POINTS = 0.5

REASONS = {
    "split_offs": "A parent swaps a subsidiary's shares at a discount, and takes small holders first.",
}


class SplitOffResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    offers: int
    taken: int
    years: float
    average_gain: float
    middle_gain: float
    worst_gain: float
    share_above_zero: float
    p_vs_market: float
    first_half: float
    second_half: float
    since_2021: float
    average_money: float
    dollars_an_offer: float
    dollars_a_year: float
    points_a_year: float
    supported: bool
    lead: bool


class SplitOffLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, SplitOffResult]


def gains(offers: pd.DataFrame, prices: pd.DataFrame, market: pd.Series) -> pd.DataFrame:
    """Gain of each offer over US shares, after costs, for offers with both closes."""
    close = prices.set_index(["offer", "side", "day"])["close"]
    days, grown = market.index, (1.0 + market).cumprod().to_numpy()
    rows = []
    for row in offers.itertuples():
        buy = days.searchsorted(row.scheduled) - BUY_BEFORE
        first_sale = days.searchsorted(row.final) + SELL_AFTER
        parent = close.get((row.offer, "parent", days[buy]))
        sales = (
            (day, close.get((row.offer, "partner", days[day])))
            for day in range(first_sale, first_sale + WAIT + 1)
        )
        sale, partner = next(((d, p) for d, p in sales if p is not None), (None, None))
        if parent is None or sale is None:
            continue
        money = SHARES * parent
        got = SHARES * row.ratio * partner * (1.0 - COST)
        moved = grown[sale] / grown[buy] - 1.0
        dollars = got - money * (1.0 + COST) - FEE - money * moved
        rows.append((row.offer, days[buy], days[sale], money, dollars, dollars / money))
    names = ["offer", "buy_day", "sale_day", "money", "dollars", "gain"]
    return pd.DataFrame(rows, columns=names)


def look(offers: pd.DataFrame, prices: pd.DataFrame, market: pd.Series) -> SplitOffLook:
    offers = offers.sort_values("scheduled", kind="stable", ignore_index=True)
    found = gains(offers, prices, market)
    gain, half = found["gain"], len(found) // 2
    first, last = found["buy_day"].min(), found["sale_day"].max()
    years = (last - first).days / 365.25
    yearly = float(found["dollars"].sum()) / years
    points = 100.0 * yearly / ACCOUNT
    p = clustered_p(gain, found["sale_day"].dt.to_period("M"))
    halves = float(gain.iloc[:half].mean()), float(gain.iloc[half:].mean())
    supported = p <= LIMIT and min(halves) > 0.0
    result = SplitOffResult(
        offers=len(offers),
        taken=len(found),
        years=years,
        average_gain=float(gain.mean()),
        middle_gain=float(gain.median()),
        worst_gain=float(gain.min()),
        share_above_zero=float((gain > 0.0).mean()),
        p_vs_market=p,
        first_half=halves[0],
        second_half=halves[1],
        since_2021=float(gain[found["buy_day"] >= pd.Timestamp("2021-01-01")].mean()),
        average_money=float(found["money"].mean()),
        dollars_an_offer=float(found["dollars"].mean()),
        dollars_a_year=yearly,
        points_a_year=points,
        supported=supported,
        lead=supported and p <= LIMIT / IDEAS_TRIED and points >= LEAST_POINTS,
    )
    return SplitOffLook(start=str(first.date()), end=str(last.date()), ideas={"split_offs": result})
