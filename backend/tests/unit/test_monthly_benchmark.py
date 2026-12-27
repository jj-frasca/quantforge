"""Synthetic exchange endpoints and after-cost comparisons for ADR-519."""

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.benchmarks.monthly import MonthlySchedule, compare_monthly
from app.research.lab.sp500 import month_returns


def schedule() -> MonthlySchedule:
    # October, shortened Friday after Thanksgiving, and December.
    closes = pd.to_datetime(["2024-10-31 20:00", "2024-11-29 18:00", "2024-12-31 21:00"], utc=True)
    return MonthlySchedule(
        closes, closes + pd.Timedelta(hours=2), closes[-1] + pd.Timedelta(days=1)
    )


def run(grid: MonthlySchedule, prices: pd.Series, delivered: pd.Series) -> None:
    opens = grid.closes[:1]
    compare_monthly(
        grid,
        prices,
        delivered,
        targets=pd.DataFrame({"A": [1.0]}, index=opens),
        returns=pd.DataFrame({"A": [0.0, 0.02]}, index=grid.closes[1:]),
        cash_returns=pd.Series(0.0, index=grid.closes[1:]),
        rebalances=opens,
        cost=0.001,
    )


def test_last_observed_can_reverse_a_funded_comparison() -> None:
    grid = schedule()
    dates = grid.closes
    stale = dates[-1] - pd.Timedelta(days=1)
    partial = pd.Series([100.0, 100.0, 100.0], index=dates[:2].append(pd.DatetimeIndex([stale])))
    observed = month_returns(partial).iloc[-1]
    assert (0.02 - observed) * 0.999 / 1.001 > 0
    with pytest.raises(ValueError, match="close instants"):
        run(grid, partial, pd.Series(partial.index, index=partial.index))
    full = compare_monthly(
        grid,
        pd.Series([100.0, 100.0, 104.0], index=dates),
        pd.Series(dates, index=dates),
        targets=pd.DataFrame({"A": [1.0]}, index=dates[:1]),
        returns=pd.DataFrame({"A": [0.0, 0.02]}, index=dates[1:]),
        cash_returns=pd.Series(0.0, index=dates[1:]),
        rebalances=dates[:1],
        cost=0.001,
    )
    assert full.vs_funded == pytest.approx(-0.02 * 0.999 / 1.001)
    assert full.vs_index == pytest.approx(1.02 * 0.999 / 1.001 - 1.04)
    assert full.monthly_active.index.equals(dates[1:])
    assert full.monthly_active.tolist() == pytest.approx([0.0, -0.02 * 0.999])


@given(st.lists(st.integers(25, 200), min_size=3, max_size=3))
def test_identical_sleeves_match_at_every_close(values: list[int]) -> None:
    grid = schedule()
    dates = grid.closes
    prices = pd.Series(values, index=dates)
    result = compare_monthly(
        grid,
        prices,
        pd.Series(grid.deadlines, index=dates),
        targets=pd.DataFrame({"A": [1.0]}, index=dates[:1]),
        returns=prices.pct_change().iloc[1:].to_frame("A"),
        cash_returns=pd.Series(0.0, index=dates[1:]),
        rebalances=dates[:1],
        cost=0.001,
    )
    assert result.vs_funded == 0
    assert (result.monthly_active == 0).all()
    assert result.benchmark.net_return + 1 == pytest.approx(
        values[-1] / values[0] * 0.999 / 1.001, abs=1e-12
    )


def test_each_delivery_must_be_known_at_its_own_deadline() -> None:
    grid = schedule()
    dates = grid.closes
    prices = pd.Series(100.0, index=dates)
    for invalid in (
        dates[1] - pd.Timedelta(seconds=1),
        grid.deadlines[1] + pd.Timedelta(seconds=1),
        pd.NaT,
    ):
        delivered = pd.Series(dates, index=dates).copy()
        delivered.iloc[1] = invalid
        with pytest.raises(ValueError, match="delivery"):
            run(grid, prices, delivered)
    with pytest.raises(ValueError, match="delivery"):
        run(grid, prices, pd.Series(dates.tz_localize(None), index=dates))
    with pytest.raises(ValueError, match="close instants"):
        run(grid, prices, pd.Series(dates, index=dates)[::-1])


def test_calendar_and_prices_are_not_inferred_from_each_other() -> None:
    grid = schedule()
    dates = grid.closes
    for ix in (dates[[0, 2]], dates[[0, 0, 2]], dates[::-1], dates[:1], dates.tz_localize(None)):
        with pytest.raises(ValueError, match="schedule"):
            MonthlySchedule(ix, ix, grid.as_of)
    for bad in (dates - pd.Timedelta(seconds=1), dates + pd.Timedelta(days=35)):
        with pytest.raises(ValueError, match="deadline"):
            MonthlySchedule(dates, bad, grid.as_of)
    with pytest.raises(ValueError, match="deadline"):
        MonthlySchedule(dates, grid.deadlines, dates[-1])
    for ix in (
        dates[:-1],
        dates[1:],
        dates[[0, 2]],
        dates[[0, 1, 1]],
        dates + pd.Timedelta(hours=1),
    ):
        with pytest.raises(ValueError, match="close instants"):
            run(grid, pd.Series(100.0, index=ix), pd.Series(ix, index=ix))
    for bad_price in (np.nan, np.inf, 0.0, -1.0):
        with pytest.raises(ValueError, match="positive"):
            run(grid, pd.Series([100, bad_price, 100], index=dates), pd.Series(dates, index=dates))


def test_good_friday_displaces_last_weekday() -> None:
    dates = pd.to_datetime(["2024-01-31 21:00", "2024-02-29 21:00", "2024-03-28 20:00"], utc=True)
    grid = MonthlySchedule(dates, dates + pd.Timedelta(hours=1), dates[-1] + pd.Timedelta(days=3))
    run(grid, pd.Series(100.0, index=dates), pd.Series(dates, index=dates))
    holiday = dates[:-1].append(pd.DatetimeIndex([dates[-1] + pd.Timedelta(days=1)]))
    with pytest.raises(ValueError, match="close instants"):
        run(grid, pd.Series(100.0, index=holiday), pd.Series(holiday, index=holiday))
