"""Companies in their first two years after a spin-off, judged once (ADR-575)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.bonds_on_top import OverlayLook, judge
from app.research.lab.funded_returns import funded_returns

START = pd.Period("2008-01", "M")
END = pd.Period("2026-06", "M")
MONTHS_HELD = 24
LEAST_PRICE = 5.0
COST = 0.0025
# With fewer companies than this, the rest of the money is in US shares.
FULL = 10

REASONS = {
    "spin_offs": "Holders who never chose a spun-off company sell it at any price.",
}


class SpinOffLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    companies: int
    average_held: float
    fewest_held: int
    yearly_turnover: float


def holdings(companies: pd.DataFrame, levels: pd.DataFrame) -> pd.DataFrame:
    """Part of the money in each company, by the month in which it is held."""
    months = pd.period_range(START, END, freq="M")
    held = pd.DataFrame(False, index=months, columns=levels.columns)
    for row in companies[companies["price"] >= LEAST_PRICE].itertuples():
        held.loc[row.bought + 1 : row.bought + MONTHS_HELD, row.symbol] = True
    trades = levels.notna() & levels.shift(1).notna()
    held &= trades.reindex(months, fill_value=False)
    return held.astype(float).div(held.sum(axis=1).clip(lower=FULL), axis=0)


def look(
    companies: pd.DataFrame, levels: pd.DataFrame, market: pd.Series, bills: pd.Series
) -> SpinOffLook:
    """`levels` holds each company's worth by month; `market` and `bills` are total returns."""
    parts = holdings(companies, levels)
    returns = (levels / levels.shift(1) - 1.0).reindex(parts.index)
    shares = market.loc[START:END]
    if len(shares) != len(parts):
        raise ValueError("the market does not cover the tested months")
    everything = np.column_stack([returns.to_numpy(), shares.to_numpy()])
    weights = np.column_stack([parts.to_numpy(), (1.0 - parts.sum(axis=1)).clip(lower=0.0)])
    net, traded = funded_returns(everything, weights, COST)
    gap = pd.Series(net, index=parts.index) - shares
    count = (parts > 0.0).sum(axis=1)
    return SpinOffLook(
        look=judge({"spin_offs": gap}, {"spin_offs": parts.sum(axis=1)}, market, bills),
        companies=int((parts > 0.0).any().sum()),
        average_held=float(count.mean()),
        fewest_held=int(count.min()),
        yearly_turnover=float(traded[1:].mean() * 12.0),
    )
