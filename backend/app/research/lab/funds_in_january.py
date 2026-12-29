"""Closed-end funds that lost most in a year, held through the next January (ADR-551)."""

import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.fund_discounts import (
    FUND_COST,
    HEDGE_COST,
    HEDGES,
    LEAST_DOLLARS,
    SIZE,
    START,
    Exposures,
    FundPanel,
    exposures,
)
from app.research.lab.timing_batch import BORROWING_SPREAD

LOSS_MONTHS = 11
LEAST_JANUARIES = 10

REASONS = {
    "funds_in_january": "Holders sell losing funds in December for the tax loss, and prices come back.",
}


class JanuaryLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    by_january: dict[str, float]
    januaries_that_gained: int
    january_vs_all_funds: float
    funds_held: dict[str, int]
    supported: bool


def losers(panel: FundPanel, found: Exposures, december: pd.Period) -> tuple[pd.Index, pd.Index]:
    """The fifth of the funds that lost most from January to November, and all that could be held."""
    past = panel.price_return.loc[december - LOSS_MONTHS : december - 1]
    whole = past.columns[past.notna().sum() == LOSS_MONTHS]
    traded = panel.daily_dollars.columns[panel.daily_dollars.loc[december] >= LEAST_DOLLARS]
    allowed = whole.intersection(traded).intersection(found.betas[december].columns)
    if len(allowed) < 50:
        raise ValueError(f"{december}: too few funds")
    lost = (1.0 + past[allowed]).prod().sort_values(kind="stable")
    return lost.index[: len(allowed) // 5], allowed


def january_gain(
    names: pd.Index, panel: FundPanel, found: Exposures, hedges: pd.DataFrame, bill: float
) -> float:
    """What a position of 1 adds in January, hedged, after buying and selling everything."""
    january = pd.Period(hedges.index[-1], "M")
    earned = panel.price_return.loc[january, names]
    if earned.isna().any():
        raise ValueError(f"{january}: a held fund has no usable return")
    # 1 pays for the shares and for the cost of buying them; selling costs the same again.
    net = (1.0 + float(earned.mean())) * (1.0 - FUND_COST) / (1.0 + FUND_COST) - 1.0
    owed = found.betas[january - 1][names].mean(axis=1)
    hedge = float((owed * (hedges.loc[january, list(HEDGES)] - bill)).sum())
    size = float(owed.abs().sum())
    return net - bill - hedge - BORROWING_SPREAD / 12.0 * (1.0 + size) - 2.0 * HEDGE_COST * size


def look(
    market: pd.Series, bills: pd.Series, panel: FundPanel, hedges: pd.DataFrame
) -> JanuaryLook:
    """All returns are monthly and total. Every month but January has no position."""
    span = pd.period_range(START, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, *panel, hedges)):
        raise ValueError("the data does not cover the tested months")
    found = exposures(panel, hedges, bills)
    gap, part = pd.Series(0.0, index=span), pd.Series(0.0, index=span)
    against, count = [], {}
    for january in span[span.month == 1]:
        chosen, allowed = losers(panel, found, january - 1)
        known = hedges.loc[:january]
        gain, usual = (
            january_gain(names, panel, found, known, float(bills.loc[january]))
            for names in (chosen, allowed)
        )
        gap.loc[january], part.loc[january] = SIZE * gain, SIZE
        against.append(gain - usual)
        count[str(january)] = len(chosen)
    name = "funds_in_january"
    result = judge({name: gap}, {name: part}, market, bills)
    by_january = {str(month): float(gap.loc[month]) for month in part.index[part > 0.0]}
    gained = sum(gain > 0.0 for gain in by_january.values())
    return JanuaryLook(
        look=result,
        by_january=by_january,
        januaries_that_gained=gained,
        january_vs_all_funds=sum(against) / len(against),
        funds_held=count,
        supported=result.ideas[name].supported and gained >= LEAST_JANUARIES,
    )
