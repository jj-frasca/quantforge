"""Industries whose own regulators have published few new rules, judged once (ADR-562)."""

from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import HOLD, IndustryPanel

START = pd.Period("2001-01", "M")
YEAR = 12
YEARS = 5
# Added to both counts, so that two rules instead of one do not look like a doubling.
FLOOR = 5.0

REASONS = {
    "few_new_rules": "New rules cost companies money, and investors may notice that slowly.",
}


class RulesLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    yearly_vs_regulated_industries: float
    regulated_industries_vs_market: float
    yearly_turnover: float
    supported: bool


def scores(rules: pd.DataFrame, regulators: Mapping[str, Sequence[str]]) -> pd.DataFrame:
    """Each month's end: how far the last year's rules fell below the five years before, in logs."""
    whole = pd.period_range(rules.index[0], rules.index[-1], freq="M")
    if not whole.equals(rules.index):
        raise ValueError("months must be consecutive")
    counts = pd.DataFrame(
        {name: rules[list(found)].sum(axis=1) for name, found in regulators.items()}
    )
    year = counts.rolling(YEAR).sum()
    usual = counts.rolling(YEAR * YEARS).sum().shift(YEAR) / YEARS
    return -np.log((year + FLOOR) / (usual + FLOOR))


def fewest(score: pd.DataFrame, live: pd.DataFrame) -> pd.DataFrame:
    """Equal parts in the ten industries with the highest scores; ties keep the column order."""
    usable = score.where(live)
    place = usable.rank(axis=1, ascending=False, method="first")
    if (usable.notna().sum(axis=1) < 2 * HOLD).any():
        raise ValueError("a month has too few ranked industries")
    return (place <= HOLD).astype(float) / HOLD


def look(
    industries: IndustryPanel,
    bills: pd.Series,
    rules: pd.DataFrame,
    regulators: Mapping[str, Sequence[str]],
) -> RulesLook:
    """`bills` are monthly returns. The industries are weighted by value inside."""
    span = pd.period_range(START, END, freq="M")
    chosen = span - 1
    names = sorted(regulators)
    if not set(names) <= set(industries.value.columns):
        raise ValueError("the list has an unknown industry")
    if not (span.isin(industries.value.index).all() and chosen.isin(rules.index).all()):
        raise ValueError("the data does not cover the tested months")
    returns = industries.value.loc[span, names]
    live = (industries.value[names].notna() & (industries.firms[names] > 0)).loc[chosen]
    score = scores(rules, regulators)[names].loc[chosen]
    everyone = live.div(live.sum(axis=1), axis=0).astype(float)

    def hold(weights: pd.DataFrame) -> tuple[pd.Series, float]:
        net, traded = funded_returns(returns.to_numpy(), weights.to_numpy(), DEFAULT_COST_RATE)
        return pd.Series(net, index=span), float(traded[1:].mean() * 6.0)

    net, turnover = hold(fewest(score, live))
    peers, _ = hold(everyone)
    market = industries.market.loc[span]
    name = "few_new_rules"
    found = judge({name: net - market}, {name: pd.Series(1.0, index=span)}, market, bills)
    over_peers = float((net - peers).mean() * 12.0)
    return RulesLook(
        look=found,
        yearly_vs_regulated_industries=over_peers,
        regulated_industries_vs_market=float((peers - market).mean() * 12.0),
        yearly_turnover=turnover,
        supported=found.ideas[name].supported and over_peers > 0.0,
    )
