"""Closed-end funds in which an outside investor has reported a large stake, judged once (ADR-568)."""

import numpy as np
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
from app.research.lab.funded_returns import funded_returns
from app.research.lab.timing_batch import BORROWING_SPREAD

MONTHS_HELD = 12
# With fewer funds than this, the rest of the money on top is not used.
FULL = 10

REASONS = {
    "activists_arrive": "An investor with a large stake can press a fund to pay out what it owns.",
}


class ActivistLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    yearly_vs_all_funds: float
    average_funds_held: float
    average_part_used: float
    yearly_turnover: float


def arrivals(filings: pd.DataFrame, funds: pd.Index, months: pd.PeriodIndex) -> pd.DataFrame:
    """True in each month in which an outside investor's first report became known.

    A report of a month's last weekday counts for the next month, because the trade is at that close.
    """
    outside = filings[filings["kind"] == "investor"]
    known = (pd.DatetimeIndex(outside["filed"]) + pd.offsets.BDay(1)).to_period("M")
    found = pd.DataFrame(False, index=months, columns=funds)
    for month, fund in zip(known, outside["fund"], strict=True):
        if month in found.index and fund in found.columns:
            found.loc[month, fund] = True
    return found


def choose(arrived: pd.DataFrame, allowed: pd.DataFrame) -> pd.DataFrame:
    """Equal parts in the funds with a report in the last twelve months, a tenth each at most."""
    recent = arrived.astype(float).rolling(MONTHS_HELD, min_periods=1).max() > 0.0
    held = recent.loc[allowed.index] & allowed
    return held.astype(float).div(held.sum(axis=1).clip(lower=FULL), axis=0)


def _hedged(
    parts: pd.DataFrame, panel: FundPanel, hedges: pd.DataFrame, bills: pd.Series, found: Exposures
) -> tuple[pd.Series, float]:
    """Gain on top of US shares, with the ups and downs of shares and bonds taken out."""
    span = pd.period_range(START, END, freq="M")
    returns = panel.price_return.loc[span, parts.columns].to_numpy()
    net, traded = funded_returns(returns, parts.to_numpy(), FUND_COST)
    owed = pd.DataFrame(
        {
            month + 1: found.betas[month].reindex(columns=parts.columns).fillna(0.0)
            @ parts.loc[month]
            for month in parts.index
        }
    ).T.loc[span]
    bill = bills.loc[span]
    used = pd.Series(parts.sum(axis=1).to_numpy(), index=span)
    hedge = (owed * hedges.loc[span, list(HEDGES)].sub(bill, axis=0)).sum(axis=1)
    trades = owed.diff().abs().sum(axis=1)
    trades.iloc[0] = owed.iloc[0].abs().sum()
    charge = (bill + BORROWING_SPREAD / 12.0) * used
    charge += BORROWING_SPREAD / 12.0 * owed.abs().sum(axis=1)
    gain = pd.Series(net, index=span) - charge - hedge - HEDGE_COST * trades
    return SIZE * gain, float(traded[1:].mean() * 6.0)


def allowed_funds(panel: FundPanel, found: Exposures) -> pd.DataFrame:
    """Funds with 36 months of values and enough trading, at each month's end before a test month."""
    chosen = pd.period_range(START, END, freq="M") - 1
    if not chosen.isin(list(found.betas)).all():
        raise ValueError("a month has no history")
    known = [panel.daily_dollars.columns.isin(found.betas[month].columns) for month in chosen]
    return panel.daily_dollars.loc[chosen].ge(LEAST_DOLLARS) & np.array(known)


def look(
    market: pd.Series,
    bills: pd.Series,
    panel: FundPanel,
    hedges: pd.DataFrame,
    filings: pd.DataFrame,
) -> ActivistLook:
    """All returns are monthly and total. `filings` has the columns filed, fund and kind."""
    span = pd.period_range(START, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, *panel, hedges)):
        raise ValueError("the data does not cover the tested months")
    found = exposures(panel, hedges, bills)
    allowed = allowed_funds(panel, found)
    months = pd.period_range(allowed.index[0] - MONTHS_HELD, allowed.index[-1], freq="M")
    parts = choose(arrivals(filings, allowed.columns, months), allowed)
    everyone = allowed.astype(float).div(allowed.sum(axis=1), axis=0)
    gap, turnover = _hedged(parts, panel, hedges, bills, found)
    peers, _ = _hedged(everyone.mul(parts.sum(axis=1), axis=0), panel, hedges, bills, found)
    name = "activists_arrive"
    used = pd.Series(SIZE * parts.sum(axis=1).to_numpy(), index=span)
    return ActivistLook(
        look=judge({name: gap}, {name: used}, market, bills),
        yearly_vs_all_funds=float((gap - peers).mean() * 12.0),
        average_funds_held=float((parts > 0.0).sum(axis=1).mean()),
        average_part_used=float(parts.sum(axis=1).mean()),
        yearly_turnover=turnover,
    )
