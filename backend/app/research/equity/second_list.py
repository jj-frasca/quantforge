"""Does what ADR-507 finds hold for pages it did not contain? One look at a second list (ADR-573)."""

from collections.abc import Mapping

import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.equity.forecast_record import (
    FIRST_MONTH,
    LIMITS,
    Outcome,
    Verdict,
    check_returns,
    verdict,
)

LIMIT = 0.05
MONTHS = max(LIMITS)
FEWEST = 40


class Repeat(BaseModel):
    model_config = ConfigDict(frozen=True)

    companies_at_start: int
    companies_ended: int
    first_list_passed: bool
    ranking: Verdict


def check_first_looks(first: Mapping[int, Outcome]) -> None:
    """Validate every first-list ranking, even after an early pass."""
    if set(first) != set(LIMITS):
        raise ValueError("the first list's three looks come before this one")
    for months, limit in LIMITS.items():
        outcome = first[months]
        ranking = outcome.ranking
        if (
            outcome.months != months
            or outcome.limit != limit
            or not 0 <= ranking.p <= 1
            or ranking.passed != (ranking.p <= limit)
        ):
            raise ValueError(f"inconsistent first list ranking at {months} months")


def repeat(
    forecasts: pd.DataFrame,
    returns: pd.DataFrame,
    ended: Mapping[str, pd.Period],
    first: Mapping[int, Outcome],
) -> Repeat:
    check_first_looks(first)
    if not returns.index.equals(pd.period_range(FIRST_MONTH, periods=MONTHS, freq="M")):
        raise ValueError(f"returns must be {MONTHS} consecutive months from {FIRST_MONTH}")
    if not returns.columns.is_unique or set(returns.columns) != set(forecasts.index):
        raise ValueError("the returns must cover exactly the frozen companies")
    check_returns(returns, ended)
    if returns.notna().sum(axis=1).min() < FEWEST:
        raise ValueError(f"a month has fewer than {FEWEST} companies")
    ranks = returns.corrwith(forecasts["base"], axis=1, method="spearman")
    passed = any(outcome.ranking.passed for outcome in first.values())
    return Repeat(
        companies_at_start=len(forecasts),
        companies_ended=len(ended),
        first_list_passed=passed,
        ranking=verdict(ranks, LIMIT, allowed=passed),
    )
