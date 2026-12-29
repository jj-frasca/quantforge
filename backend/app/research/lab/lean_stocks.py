"""Industries with little in stock or many orders for what they sell, judged once (ADR-563)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import IndustryPanel

START = pd.Period("1993-07", "M")
# The slowest of the three reports is about seven weeks old; a third month covers most delays.
PUBLISHED = 3

REASONS = {
    "lean_stocks": "Goods pile up when managers hope for too much, and price cuts follow.",
    "full_order_books": "Orders show coming sales before company reports do.",
}
HELD = {"lean_stocks": 10, "full_order_books": 4}


class StocksResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    industries: int
    yearly_vs_peers: float
    peers_vs_market: float
    yearly_turnover: float
    supported: bool


class StocksLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    ideas: dict[str, StocksResult]


def scores(table: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Each month's end, from figures published by then. `table` has a column per industry."""
    stocks, sales, orders = table["stocks"], table["sales"], table["orders"]
    whole = pd.period_range(sales.index[0], sales.index[-1], freq="M")
    if any(not whole.equals(frame.index) for frame in table.values()):
        raise ValueError("months must be consecutive")
    recent = sales.rolling(3).sum()
    lean = np.log(recent / recent.shift(12)) - np.log(stocks / stocks.shift(12))
    booked = orders.rolling(12).sum() / sales[orders.columns].rolling(12).sum()
    return {
        "lean_stocks": lean.shift(PUBLISHED),
        "full_order_books": booked.shift(PUBLISHED),
    }


def highest(score: pd.DataFrame, live: pd.DataFrame, count: int) -> pd.DataFrame:
    """Equal parts in the `count` industries with the highest scores; ties keep the column order."""
    usable = score.where(live)
    if (usable.notna().sum(axis=1) < 2 * count).any():
        raise ValueError("a month has too few ranked industries")
    place = usable.rank(axis=1, ascending=False, method="first")
    return (place <= count).astype(float) / count


def look(industries: IndustryPanel, bills: pd.Series, table: dict[str, pd.DataFrame]) -> StocksLook:
    """`bills` are monthly returns. The industries are weighted by value inside."""
    span = pd.period_range(START, END, freq="M")
    chosen = span - 1
    known = scores(table)
    if not (span.isin(industries.value.index).all() and chosen.isin(table["sales"].index).all()):
        raise ValueError("the data does not cover the tested months")
    market = industries.market.loc[span]
    gaps: dict[str, pd.Series] = {}
    extra: dict[str, dict[str, float]] = {}
    for idea, count in HELD.items():
        names = list(known[idea].columns)
        if not set(names) <= set(industries.value.columns):
            raise ValueError("the table has an unknown industry")
        returns = industries.value.loc[span, names].to_numpy()
        live = (industries.value[names].notna() & (industries.firms[names] > 0)).loc[chosen]
        weights = highest(known[idea].loc[chosen], live, count)
        everyone = live.div(live.sum(axis=1), axis=0).astype(float)
        net, traded = funded_returns(returns, weights.to_numpy(), DEFAULT_COST_RATE)
        peers, _ = funded_returns(returns, everyone.to_numpy(), DEFAULT_COST_RATE)
        gaps[idea] = pd.Series(net, index=span) - market
        extra[idea] = {
            "industries": len(names),
            "yearly_vs_peers": float((net - peers).mean() * 12.0),
            "peers_vs_market": float((peers - market.to_numpy()).mean() * 12.0),
            "yearly_turnover": float(traded[1:].mean() * 6.0),
        }
    held = {idea: pd.Series(1.0, index=span) for idea in gaps}
    found = judge(gaps, held, market, bills)
    return StocksLook(
        look=found,
        ideas={
            idea: StocksResult.model_validate(
                {
                    **values,
                    "supported": found.ideas[idea].supported and values["yearly_vs_peers"] > 0.0,
                }
            )
            for idea, values in extra.items()
        },
    )
