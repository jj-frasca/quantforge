"""Industries that do badly when workers become scarce, judged once (ADR-570)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, judge
from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.lean_stocks import StocksLook, StocksResult, highest

START = pd.Period("2004-03", "M")
HELD = 10
WINDOW = 36
# Job openings appear about six weeks after their month.
PUBLISHED = 2
# Without a cap, April 2020 alone would decide the loadings for three years.
CAP = 0.20

REASONS = {
    "hurt_by_scarce_workers": "Industries that fall when workers become scarce must pay more to be held.",
}


def tightness_changes(table: pd.DataFrame) -> pd.Series:
    """Monthly log changes of job openings for each unemployed person, over missing months too."""
    tight = np.log(table["openings"] / table["unemployed"]).dropna()
    return tight.diff().dropna().clip(-CAP, CAP)


def loadings(
    returns: pd.DataFrame,
    market: pd.Series,
    bills: pd.Series,
    changes: pd.Series,
    chosen: pd.PeriodIndex,
) -> pd.DataFrame:
    """How far each industry moves with tightness beyond the market, known at each chosen end."""
    months = changes.index
    excess = returns.sub(bills, axis=0).reindex(months).to_numpy()
    plain = (market - bills).reindex(months).to_numpy()
    found = []
    for month in chosen:
        stop = int((months <= month - PUBLISHED).sum())
        if stop < WINDOW:
            raise ValueError("a month has too few figures before it")
        rows = slice(stop - WINDOW, stop)
        causes = np.column_stack([np.ones(WINDOW), plain[rows], changes.to_numpy()[rows]])
        found.append((np.linalg.pinv(causes) @ excess[rows])[2])
    return pd.DataFrame(np.array(found), chosen, returns.columns)


def look(industries: IndustryPanel, bills: pd.Series, changes: pd.Series) -> StocksLook:
    """`bills` are monthly returns. The industries are weighted by value inside."""
    span = pd.period_range(START, END, freq="M")
    chosen = span - 1
    if changes.index[-1] < chosen[-1] - PUBLISHED or not span.isin(industries.value.index).all():
        raise ValueError("the data does not cover the tested months")
    score = -loadings(industries.value, industries.market, bills, changes, chosen)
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
