"""One test of industries where more companies' insiders buy than usual (ADR-505)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import IndustryPanel, net_returns, one_sided_p, target_weights

START = pd.Period("2007-07", "M")
END = pd.Period("2026-10", "M")
MIDDLE = pd.Period("2017-02", "M")
USUAL_MONTHS = 60
MIN_MONTHS = 12
MIN_ACTIVE = 10
ALPHA = 0.05


class InsiderResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    yearly_return: float
    yearly_vs_market: float
    ratio_vs_market: float
    p_vs_market: float
    first_half_vs_market: float
    second_half_vs_market: float
    yearly_turnover: float
    equal_parts_vs_all_equal: float
    supported: bool


def unusual_buying(buyers: pd.DataFrame, active: pd.DataFrame) -> pd.DataFrame:
    """Share of companies with an insider purchase, less the industry's average up to then."""
    share = (buyers / active).where(active >= MIN_ACTIVE)
    return share - share.rolling(USUAL_MONTHS, min_periods=MIN_MONTHS).mean()


def by_value(industries: IndustryPanel, chosen: np.ndarray) -> np.ndarray:
    """The chosen industries weighted by market value at the start of the decision month."""
    value = (industries.firms * industries.size).to_numpy(dtype=np.float64)
    held = np.where(chosen > 0.0, value, 0.0)
    if not np.isfinite(held).all():
        raise ValueError("a chosen industry has no market value")
    total = held.sum(axis=1, keepdims=True)
    return np.divide(held, total, out=np.zeros_like(held), where=total > 0.0)


def run_once(
    industries: IndustryPanel, buyers: pd.DataFrame, active: pd.DataFrame
) -> InsiderResult:
    """`buyers` and `active` have a row for each month and a column for each industry."""
    industries = industries.until(END)
    index, names = industries.value.index, industries.value.columns
    if set(buyers.columns) != set(names) or set(active.columns) != set(names):
        raise ValueError("the tables cover other industries")
    score = unusual_buying(buyers, active).reindex(index=index, columns=names)
    decisions = score.loc[START - 1 : END - 1]
    if (decisions.notna().sum(axis=1) < 40).any():
        raise ValueError("a month has too few ranked industries")
    chosen = target_weights(industries, score)
    weights = by_value(industries, chosen)
    net = net_returns(industries, weights).loc[START:]
    gap = net - industries.market.reindex(net.index)
    equal = net_returns(industries, chosen).loc[START:]
    everything = net_returns(industries, target_weights(industries, None)).loc[START:]
    traded = pd.Series(np.abs(np.diff(weights, axis=0, prepend=0.0)).sum(axis=1), index=index)
    first, second = gap.loc[:MIDDLE].mean() * 12.0, gap.loc[MIDDLE + 1 :].mean() * 12.0
    p = one_sided_p(gap)
    return InsiderResult(
        start=str(net.index[0]),
        end=str(net.index[-1]),
        yearly_return=float(net.mean() * 12.0),
        yearly_vs_market=float(gap.mean() * 12.0),
        ratio_vs_market=float(gap.mean() / gap.std() * 12.0**0.5),
        p_vs_market=p,
        first_half_vs_market=float(first),
        second_half_vs_market=float(second),
        yearly_turnover=float(traded.loc[START - 1 : END - 1].mean() * 6.0),
        equal_parts_vs_all_equal=float((equal - everything).mean() * 12.0),
        supported=bool(p <= ALPHA and first > 0.0 and second > 0.0),
    )
