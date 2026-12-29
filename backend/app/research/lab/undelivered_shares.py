"""Industries whose sold shares are nearly always delivered on time, judged once (ADR-572)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, judge
from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.lean_stocks import StocksLook, StocksResult, highest

START = pd.Period("2012-08", "M")
HELD = 10
YEAR = 12
FEWEST = 5

REASONS = {
    "few_undelivered": "Shares that are hard to borrow stay too dear, because doubters cannot sell them.",
}


def scores(
    undelivered: pd.DataFrame, companies: pd.DataFrame, chosen: pd.PeriodIndex
) -> pd.DataFrame:
    """Minus the yearly average share left undelivered, up to the month before each choice."""
    needed = pd.period_range(chosen[0] - YEAR, chosen[-1] - 1, freq="M")
    if not (needed.isin(undelivered.index).all() and needed.isin(companies.index).all()):
        raise ValueError("a choice needs the twelve months before it")
    # A running sum would keep rounding errors from months that have left the year.
    years = np.lib.stride_tricks.sliding_window_view(undelivered.loc[needed].to_numpy(), YEAR, 0)
    average = pd.DataFrame(years.mean(axis=2), needed[YEAR - 1 :], undelivered.columns)
    known = average.where(companies.loc[average.index] >= FEWEST).shift(1, freq="M")
    return -known.reindex(chosen)


def look(
    industries: IndustryPanel,
    bills: pd.Series,
    undelivered: pd.DataFrame,
    companies: pd.DataFrame,
) -> StocksLook:
    """`bills` are monthly returns. The industries are weighted by value inside."""
    if set(undelivered.columns) != set(industries.value.columns):
        raise ValueError("the tables must have the same industries")
    span = pd.period_range(START, END, freq="M")
    chosen = span - 1
    score = scores(undelivered, companies, chosen)[industries.value.columns]
    market = industries.market.loc[span]
    returns = industries.value.loc[span].to_numpy()
    live = (industries.value.notna() & (industries.firms > 0)).loc[chosen]
    weights = highest(score, live, HELD)
    everyone = live.div(live.sum(axis=1), axis=0).astype(float)
    net, traded = funded_returns(returns, weights.to_numpy(), DEFAULT_COST_RATE)
    peers, _ = funded_returns(returns, everyone.to_numpy(), DEFAULT_COST_RATE)
    (idea,) = REASONS
    gap = pd.Series(net, index=span) - market
    found = judge({idea: gap}, {idea: pd.Series(1.0, index=span)}, market, bills)
    vs_peers = float((net - peers).mean() * 12.0)
    result = StocksResult(
        industries=live.shape[1],
        yearly_vs_peers=vs_peers,
        peers_vs_market=float((peers - market.to_numpy()).mean() * 12.0),
        yearly_turnover=float(traded[1:].mean() * 6.0),
        supported=found.ideas[idea].supported and vs_peers > 0.0,
    )
    return StocksLook(look=found, ideas={idea: result})
