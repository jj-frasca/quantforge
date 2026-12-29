"""The note rule of ADR-535 on a real fund and the S&P 500, judged once (ADR-539)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import ALPHA, END, OverlayResult, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

FIRST = pd.Period("1991-11", "M")
START = pd.Period("1992-11", "M")

# Dollars a share from realized gains that the price vendor leaves out, from the fund's filings.
MISSING_PAYMENTS = {"1992-12": 0.017, "1993-12": 0.413, "1994-12": 0.027}


class RealResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    rule: OverlayResult
    yearly_if_always: float
    bar: float
    real: bool
    lead: bool


def fund_returns(table: pd.DataFrame) -> pd.Series:
    returns = table["fund_level"].pct_change()
    before = table["fund_price"].shift(1)
    for month, paid in MISSING_PAYMENTS.items():
        returns.loc[month] += paid / before.loc[month]
    return returns


def look(table: pd.DataFrame, bills: pd.Series, tried: int) -> RealResult:
    """`table` holds month-end levels. `tried` is the number of ideas in the ledger."""
    span = pd.period_range(FIRST - 1, END, freq="M")
    if not (span.isin(table.index).all() and span.isin(bills.index).all()):
        raise ValueError("the prices or bills do not cover the tested months")
    table, bills = table.loc[span], bills.loc[span]
    extra = fund_returns(table) - bills
    year = np.log1p(extra).rolling(12).sum()
    held = (year > 0.0).astype(float).where(year.notna()).shift(1).loc[START:]
    paid = (extra - BORROWING_SPREAD / 12.0).loc[START:]
    gap = held * paid - DEFAULT_COST_RATE * held.diff().abs().fillna(held)
    found = judge({"rule": gap}, {"rule": held}, table["index_level"].pct_change(), bills)
    rule, bar = found.ideas["rule"], ALPHA / tried
    return RealResult(
        start=found.start,
        end=found.end,
        rule=rule,
        yearly_if_always=float(paid.mean() * 12.0),
        bar=bar,
        real=rule.supported,
        lead=rule.supported and max(rule.p_vs_market, rule.p_sharpe) <= bar,
    )
