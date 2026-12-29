"""Prospective monthly comparisons on independently supplied exchange closes (ADR-519)."""

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
import pandas as pd

from app.research.lab.funded_period import FundedPeriod, scheduled_period


@dataclass(frozen=True)
class MonthlySchedule:
    """UTC close instants and the latest permitted delivery of each endpoint."""

    closes: pd.DatetimeIndex
    deadlines: pd.DatetimeIndex
    as_of: pd.Timestamp

    def __post_init__(self) -> None:
        dates = self.closes
        if len(dates) < 2 or str(dates.tz) != "UTC" or dates.hasnans:
            raise ValueError("schedule needs an opening and subsequent UTC closes")
        months = dates.tz_convert("America/New_York").tz_localize(None).to_period("M")
        if not months.equals(pd.period_range(months[0], periods=len(months), freq="M")):
            raise ValueError("schedule must span consecutive exchange months")
        deadlines = self.deadlines
        if (
            str(deadlines.tz) != "UTC"
            or len(deadlines) != len(dates)
            or deadlines.hasnans
            or pd.isna(self.as_of)
            or self.as_of.tz is None
            or (deadlines < dates).any()
            or (deadlines[:-1] >= dates[1:]).any()
            or deadlines[-1] > self.as_of
        ):
            raise ValueError("each deadline must follow its close, precede the next and be known")


@dataclass(frozen=True)
class MonthlyComparison:
    """Wealth differences are per starting dollar. Monthly active is net minus net."""

    strategy: FundedPeriod
    benchmark: FundedPeriod
    vs_index: float
    vs_funded: float
    monthly_active: pd.Series


def _net_path(result: FundedPeriod) -> npt.NDArray[np.float64]:
    marks = np.array([1.0, *(step.close for step in result.steps)])
    marks[-1] -= result.sale_fee
    return np.asarray(marks[1:] / marks[:-1] - 1, dtype=np.float64)


def compare_monthly(
    schedule: MonthlySchedule,
    levels: pd.Series,
    delivered_at: pd.Series,
    *,
    targets: pd.DataFrame,
    returns: pd.DataFrame,
    cash_returns: pd.Series,
    rebalances: pd.DatetimeIndex,
    cost: float,
) -> MonthlyComparison:
    """Compare a scheduled account to a gross index and a funded tracking proxy.

    Supply rights-cleared gross total-return levels and actual delivery instants
    indexed by the same expected UTC closes. The caller verifies the source,
    trading calendar, vintage, currency, strategy data and target availability.
    """
    dates = schedule.closes
    if not dates.equals(levels.index) or not dates.equals(delivered_at.index):
        raise ValueError("benchmark rows must match the declared close instants")
    if not isinstance(delivered_at.dtype, pd.DatetimeTZDtype):
        raise ValueError("delivery times must be timezone-aware")
    delivered = pd.DatetimeIndex(delivered_at)
    if delivered.hasnans or (delivered < dates).any() or (delivered > schedule.deadlines).any():
        raise ValueError("benchmark delivery outside the permitted interval")
    prices = levels.to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(prices).all() or (prices <= 0).any():
        raise ValueError("expected positive finite index levels at all closes")
    index_returns = pd.DataFrame({"index": prices[1:] / prices[:-1] - 1}, index=dates[1:])
    benchmark = scheduled_period(
        pd.DataFrame({"index": [1.0]}, index=dates[:1]),
        index_returns,
        cash_returns,
        calendar=dates,
        rebalances=dates[:1],
        cost=cost,
    )
    strategy = scheduled_period(
        targets,
        returns,
        cash_returns,
        calendar=dates,
        rebalances=rebalances,
        cost=cost,
    )
    return MonthlyComparison(
        strategy,
        benchmark,
        strategy.net_return - benchmark.gross_return,
        strategy.net_return - benchmark.net_return,
        pd.Series(_net_path(strategy) - _net_path(benchmark), index=dates[1:], name="net_active"),
    )
