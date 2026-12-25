"""One stricter test of `partners_year` on years it has never seen (ADR-511)."""

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.funded_returns import funded_returns
from app.research.lab.industry_batch import IndustryPanel, one_sided_p, target_weights
from app.research.lab.linked_industries import (
    END,
    GROUPS,
    MIN_INDUSTRIES,
    PRINTED,
    START,
    group_returns,
    scores,
    to_industries,
)

FIRST = pd.Period("1927-07", "M")
# The 1947 table was not in print yet for its first years. It is the oldest there is.
EARLY_PRINTED = {1947: 1926, 1958: 1964, 1963: 1969}
ALPHA = 0.05


class Span(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    partners_vs_market: float
    partners_p: float
    own_trend_vs_market: float
    share_of_own_trend: float
    added_by_partners: float
    added_p: float


class FollowUp(BaseModel):
    model_config = ConfigDict(frozen=True)

    unseen: Span
    seen: Span
    supported: bool


def own_trend(industries: IndustryPanel) -> pd.DataFrame:
    """Each industry's own rise over a year, measured like its partners' rise."""
    return to_industries(industries, np.log1p(group_returns(industries)).rolling(12).sum())


def added(partners: pd.Series, own: pd.Series) -> tuple[pd.Series, float]:
    """What is left of one gap after taking out its usual share of the other."""
    share = float(np.cov(partners, own)[0, 1] / np.var(own, ddof=1))
    return partners - share * own, share


def _gap(
    industries: IndustryPanel, score: pd.DataFrame, first: pd.Period, last: pd.Period
) -> pd.Series:
    index = industries.value.index
    begin, end = index.get_loc(first), index.get_loc(last) + 1
    linked = [name for members in GROUPS.values() for name in members]
    # Companies are counted at a month's start, so an industry about to be empty is known.
    score = score.where(industries.firms.shift(-1) != 0)
    live = industries.value.notna() & (industries.firms > 0)
    ready = (score.notna() & live)[linked].iloc[begin - 1 : end - 1]
    if (ready.sum(axis=1) < MIN_INDUSTRIES).any():
        raise ValueError("a month has too few ranked industries")
    net, _ = funded_returns(
        industries.value.to_numpy(dtype=np.float64)[begin:end],
        target_weights(industries, score)[begin - 1 : end - 1],
        DEFAULT_COST_RATE,
    )
    return pd.Series(net, index=index[begin:end]) - industries.market.iloc[begin:end]


def _span(
    industries: IndustryPanel, score: pd.DataFrame, first: pd.Period, last: pd.Period
) -> Span:
    partners = _gap(industries, score, first, last)
    own = _gap(industries, own_trend(industries), first, last)
    left, share = added(partners, own)
    return Span(
        start=str(first),
        end=str(last),
        partners_vs_market=float(partners.mean() * 12.0),
        partners_p=one_sided_p(partners),
        own_trend_vs_market=float(own.mean() * 12.0),
        share_of_own_trend=share,
        added_by_partners=float(left.mean() * 12.0),
        added_p=one_sided_p(left),
    )


def run_once(industries: IndustryPanel, early: pd.DataFrame, late: pd.DataFrame) -> FollowUp:
    industries = industries.until(END)
    before = scores(industries, early, EARLY_PRINTED)["partners_year"]
    after = scores(industries, late, PRINTED)["partners_year"]
    unseen = _span(industries, before, FIRST, START - 1)
    seen = _span(industries, after, START, END)
    return FollowUp(
        unseen=unseen,
        seen=seen,
        supported=unseen.partners_vs_market > 0.0
        and unseen.partners_p <= ALPHA
        and unseen.added_by_partners > 0.0
        and unseen.added_p <= ALPHA
        and seen.added_by_partners > 0.0,
    )
