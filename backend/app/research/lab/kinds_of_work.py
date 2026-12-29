"""Industries judged by the kinds of work their people do, once (ADR-569)."""

from typing import NamedTuple

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, judge
from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.lean_stocks import StocksLook, StocksResult, highest

START = pd.Period("2005-01", "M")
HELD = 10

REASONS = {
    "mobile_workers": "Workers who can go elsewhere must be paid in bad years, so owners carry more risk.",
    "shared_workers": "News for one industry reaches others that hire the same kinds of workers a month late.",
}


class Work(NamedTuple):
    """Tables by survey year: how mobile each industry's workers are, and how alike two are."""

    mobile: pd.DataFrame
    alike: dict[int, pd.DataFrame]


def table_year(chosen: pd.Period) -> int:
    """The May survey counts from December of the next year, months after every known release."""
    return int(chosen.year) - (1 if chosen.month == 12 else 2)


def scores(returns: pd.DataFrame, work: Work, chosen: pd.PeriodIndex) -> dict[str, pd.DataFrame]:
    """Each chosen month's end. `returns` has the columns of the tables."""
    years = [table_year(month) for month in chosen]
    if not (chosen.isin(returns.index).all() and set(years) <= set(work.mobile.index)):
        raise ValueError("the data does not cover the tested months")
    last = returns.loc[chosen].to_numpy()
    partners = np.empty_like(last)
    for row, year in enumerate(years):
        alike = work.alike[year].to_numpy()
        there = ~np.isnan(last[row])
        partners[row] = alike[:, there] @ last[row, there] / alike[:, there].sum(axis=1)
    mobile = work.mobile.loc[years].set_axis(chosen, axis=0)
    return {
        "mobile_workers": mobile,
        "shared_workers": pd.DataFrame(partners, chosen, returns.columns),
    }


def look(industries: IndustryPanel, bills: pd.Series, work: Work) -> StocksLook:
    """`bills` are monthly returns. The industries are weighted by value inside."""
    span = pd.period_range(START, END, freq="M")
    chosen = span - 1
    names = list(work.mobile.columns)
    if not set(names) <= set(industries.value.columns):
        raise ValueError("the table has an unknown industry")
    known = scores(industries.value[names], work, chosen)
    market = industries.market.loc[span]
    returns = industries.value.loc[span, names].to_numpy()
    live = (industries.value[names].notna() & (industries.firms[names] > 0)).loc[chosen]
    everyone = live.div(live.sum(axis=1), axis=0).astype(float)
    peers, _ = funded_returns(returns, everyone.to_numpy(), DEFAULT_COST_RATE)
    gaps: dict[str, pd.Series] = {}
    extra: dict[str, dict[str, float]] = {}
    for idea, score in known.items():
        weights = highest(score, live, HELD)
        net, traded = funded_returns(returns, weights.to_numpy(), DEFAULT_COST_RATE)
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
