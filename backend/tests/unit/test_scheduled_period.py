"""Trading schedules and mark calendars have different economic meanings (ADR-516)."""

import numpy as np
import pandas as pd
import pytest

from app.research.cross_sectional.published_portfolio import funded_hold
from app.research.lab.funded_period import funded_period, scheduled_period


def test_entry_only_is_fixed_units_and_repeating_weights_trades() -> None:
    dates = pd.date_range("2000-01-03", periods=3)
    prices = pd.DataFrame({"A": [100, 200, 100], "B": [100, 100, 100]}, index=dates)
    gains = prices.pct_change().iloc[1:]
    rates = pd.Series(0.0, index=dates[1:])
    orders = pd.DataFrame(0.5, index=dates[:-1], columns=gains.columns)
    hold = scheduled_period(
        orders.iloc[:1], gains, rates, calendar=dates, rebalances=dates[:1], cost=0.001
    )
    oracle = funded_hold(prices, cost_rate=0.001)
    for field in ("gross_return", "net_return", "turnover", "fees", "max_drawdown"):
        assert getattr(hold, field) == pytest.approx(getattr(oracle, field), abs=1e-12)
    assert hold.steps[1].turnover == hold.steps[1].fee == 0
    reset = scheduled_period(
        orders, gains, rates, calendar=dates, rebalances=dates[:-1], cost=0.001
    )
    assert reset == funded_period(orders, gains, rates, cost=0.001)
    assert reset.net_return - hold.net_return > 0.10


def test_cash_accrues_during_hold_and_funds_scheduled_switch() -> None:
    dates = pd.period_range("2001-01", periods=4, freq="M")
    trades = dates[[0, 2]]
    orders = pd.DataFrame({"A": [0.5, 0], "B": [0, 1.0]}, index=trades)
    gains = pd.DataFrame({"A": [0.2, -0.5, np.nan], "B": [np.nan, np.nan, 0.1]}, index=dates[1:])
    rates = pd.Series([0.02, 0.1, 0], index=dates[1:])
    result = scheduled_period(orders, gains, rates, calendar=dates, rebalances=trades, cost=0.001)
    unit = 0.5 / 1.0005
    hold = result.steps[1]
    assert hold.exposure == pytest.approx(1.2 / 2.22)
    assert hold.cash == pytest.approx(unit * 1.02)
    assert hold.invested == pytest.approx(unit * 1.2)
    assert hold.turnover == hold.fee == 0
    buy = unit * (0.6 * 0.999 + 1.02 * 1.1) / 1.001
    assert result.steps[2].turnover == pytest.approx(unit * 0.6 + buy)
    assert result.net_return == pytest.approx(buy * 1.1 * 0.999 - 1)
    assert result.gross_return == pytest.approx(0.5 * (0.6 + 1.02 * 1.1) * 1.1 - 1)
    gains.iloc[1, 0] = np.nan
    with pytest.raises(ValueError, match="held asset"):
        scheduled_period(orders, gains, rates, calendar=dates, rebalances=trades, cost=0.001)
    gains.iloc[0, 0] = -1
    wiped = scheduled_period(orders, gains, rates, calendar=dates, rebalances=trades, cost=0.001)
    assert wiped.steps[1].exposure == 0
    orders.iloc[0, 0] = 1
    with pytest.raises(ValueError, match="total loss"):
        scheduled_period(orders, gains, rates, calendar=dates, rebalances=trades, cost=0.001)


def test_declared_calendar_and_decisions_are_independent_of_observed_rows() -> None:
    dates = pd.date_range("2001-01-01", periods=4)
    gains = pd.DataFrame({"A": [0.1, 0.2, 0.3]}, index=dates[1:])
    rates = pd.Series(0.0, index=dates[1:])
    orders = pd.DataFrame({"A": [0.5]}, index=dates[:1])
    for bad in [dates[:0], dates[1:2], dates[[0, 3]], dates[[0, 0]], dates[[0, 2, 1]]]:
        with pytest.raises(ValueError, match="schedule"):
            scheduled_period(
                orders.reindex(bad), gains, rates, calendar=dates, rebalances=bad, cost=0
            )
    with pytest.raises(ValueError, match="schedule"):
        scheduled_period(orders, gains, rates, calendar=dates, rebalances=dates[:2], cost=0)
    with pytest.raises(ValueError, match="calendar"):
        scheduled_period(
            orders, gains.iloc[1:], rates.iloc[1:], calendar=dates, rebalances=dates[:1], cost=0
        )


def test_later_trade_uses_drifted_weights_even_when_target_is_unchanged() -> None:
    dates = pd.date_range("2001-01-01", periods=4)
    trades = dates[[0, 2]]
    orders = pd.DataFrame(0.5, index=trades, columns=["A", "B"])
    gains = pd.DataFrame({"A": [1.0, 0.0, -0.5], "B": [0.0, 0.0, 0.0]}, index=dates[1:])
    rates = pd.Series(0.0, index=dates[1:])
    result = scheduled_period(orders, gains, rates, calendar=dates, rebalances=trades, cost=0.001)
    # Sell the winner and buy the laggard. The difference between the two
    # pre-trade positions is total traded, even after funding the fee.
    unit = 1 / 1.001
    assert result.steps[1].turnover == 0
    assert result.steps[2].turnover == pytest.approx(0.5 * unit)
    assert result.net_return == pytest.approx(0.75 * (1.5 - 0.0005) * unit * 0.999 - 1)
    assert result.gross_return == pytest.approx(0.125)
    gains.iloc[-1, 0] = 0.3
    changed = scheduled_period(orders, gains, rates, calendar=dates, rebalances=trades, cost=0.001)
    assert changed.steps[:2] == result.steps[:2]
    assert changed.steps[2].turnover == result.steps[2].turnover
