"""Industries chosen by how they move with inflation, judged once (ADR-571)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, judge
from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.lean_stocks import StocksLook, StocksResult, highest

START = pd.Period("1931-09", "M")
HELD = 10
WINDOW = 60
# Prices appear within a month today; the second month covers slower early years.
PUBLISHED = 2

REASONS = {
    "hurt_by_inflation": "Shares that fall when inflation rises must pay more to be held.",
}


def shocks(prices: pd.Series) -> pd.Series:
    """Monthly change in yearly inflation. It needs no seasonal adjustment."""
    yearly = np.log(prices / prices.shift(12))
    return yearly.diff().dropna()


def loadings(
    returns: pd.DataFrame, bills: pd.Series, shock: pd.Series, chosen: pd.PeriodIndex
) -> pd.DataFrame:
    """Slope of each industry on the shocks of the last 60 months, known at each chosen end."""
    shock = shock[shock.index.isin(returns.index)]
    excess = returns.sub(bills, axis=0).loc[shock.index].to_numpy()
    moves = shock.to_numpy()
    found = []
    for month in chosen:
        stop = int((shock.index <= month - PUBLISHED).sum())
        if stop < WINDOW:
            raise ValueError("a month has too few figures before it")
        rows = slice(stop - WINDOW, stop)
        centred = moves[rows] - moves[rows].mean()
        found.append(centred @ excess[rows] / (centred @ centred))
    return pd.DataFrame(np.array(found), chosen, returns.columns)


def look(industries: IndustryPanel, bills: pd.Series, prices: pd.Series) -> StocksLook:
    """`bills` are monthly returns. The industries are weighted by value inside."""
    span = pd.period_range(START, END, freq="M")
    chosen = span - 1
    if prices.index[-1] < chosen[-1] - PUBLISHED or not span.isin(industries.value.index).all():
        raise ValueError("the data does not cover the tested months")
    score = -loadings(industries.value, bills, shocks(prices), chosen)
    market = industries.market.loc[span]
    gone = industries.value.isna() & (industries.firms == 0)
    returns = industries.value.mask(gone, 0.0).loc[span].to_numpy()
    live = (industries.value.notna() & (industries.firms > 0)).loc[chosen]
    everyone = live.div(live.sum(axis=1), axis=0).astype(float)
    peers, _ = funded_returns(returns, everyone.to_numpy(), DEFAULT_COST_RATE)
    net, traded = funded_returns(returns, highest(score, live, HELD).to_numpy(), DEFAULT_COST_RATE)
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
