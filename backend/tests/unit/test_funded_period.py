"""Synthetic cash and liquidation checks for ADR-515."""

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.cross_sectional.published_portfolio import funded_hold
from app.research.lab.funded_period import funded_period
from app.research.lab.industry_batch import IndustryPanel, net_returns


def test_funded_period_matches_funded_hold_and_separates_first_mark() -> None:
    dates = pd.date_range("2000-01-03", periods=3)
    prices = pd.DataFrame({"A": [100.0, 120.0, 120.0]}, index=dates)
    asset = prices.pct_change()
    weights = pd.DataFrame({"A": [1.0, 1.0]}, index=dates[:-1])
    cash = pd.Series(0.0, index=dates[1:])
    result = funded_period(weights, asset.iloc[1:], cash, cost=0.001)
    hold = funded_hold(prices, cost_rate=0.001)
    assert result.net_return == pytest.approx(hold.net_return, abs=1e-12)
    assert result.gross_return == pytest.approx(hold.gross_return, abs=1e-12)
    assert result.fees == pytest.approx(hold.fees, abs=1e-12)
    assert result.turnover == pytest.approx(hold.turnover, abs=1e-12)
    assert result.max_drawdown == pytest.approx(hold.max_drawdown, abs=1e-12)
    panel = IndustryPanel(asset, asset, prices, prices, asset["A"])
    prior = net_returns(panel, np.ones((3, 1)), cost_rate=0.001)
    assert 1 + prior.iloc[1] - result.steps[0].close > 0.0001


def test_funded_period_cash_interest_changes_the_second_purchase() -> None:
    dates = pd.period_range("2001-01", periods=3, freq="M")
    target = pd.DataFrame({"A": [0.5, 0.5]}, index=dates[:-1])
    asset = pd.DataFrame({"A": [0.0, 0.0]}, index=dates[1:])
    rates = pd.Series([0.02, 0.0], index=dates[1:])
    result = funded_period(target, asset, rates, cost=0.001)
    first, second = result.steps
    # Cash earns 2% on half the funded account. Spend half that gain less buy fees.
    left = 1 / 1.0005
    purchase = 0.005 * left / 1.0005
    assert first.cash == pytest.approx(left / 2, abs=1e-12)
    assert second.turnover == pytest.approx(purchase, abs=1e-12)
    assert second.cash == pytest.approx(second.invested, abs=1e-12)
    assert result.sale == pytest.approx(left / 2 + purchase, abs=1e-12)
    assert result.gross_return == pytest.approx(0.01, abs=1e-12)
    assert 1 + result.net_return == pytest.approx(second.cash + result.sale * 0.999, abs=1e-12)


def test_funded_period_switch_sells_at_open_without_requiring_later_payoff() -> None:
    dates = pd.date_range("2001-01-01", periods=3)
    target = pd.DataFrame(np.eye(2), index=dates[:-1])
    asset = pd.DataFrame([[0.1, np.nan], [np.nan, -0.2]], index=dates[1:])
    rates = pd.Series(0.0, index=dates[1:])
    result = funded_period(target, asset, rates, cost=0.001)
    expected = 1.1 * 0.8 * (0.999 / 1.001) ** 2
    assert result.net_return == pytest.approx(expected - 1, abs=1e-12)
    assert result.max_drawdown == pytest.approx(expected / (1.1 / 1.001) - 1, abs=1e-12)
    asset.iloc[1, 1] = np.nan
    with pytest.raises(ValueError, match="held asset"):
        funded_period(target, asset, rates, cost=0.001)


def test_funded_period_total_loss_is_terminal() -> None:
    dates = pd.date_range("2001-01-01", periods=3)
    target = pd.DataFrame({"A": [1.0, 0.0]}, index=dates[:-1])
    asset = pd.DataFrame({"A": [-1.0, 0.0]}, index=dates[1:])
    rates = pd.Series(0.0, index=dates[1:])
    result = funded_period(target.iloc[:1], asset.iloc[:1], rates.iloc[:1], cost=0.001)
    assert result.max_drawdown == result.net_return == -1
    assert result.sale == result.sale_fee == 0
    with pytest.raises(ValueError, match="total loss"):
        funded_period(target, asset, rates, cost=0.001)


def test_funded_period_refuses_misalignment_and_implicit_borrowing() -> None:
    dates = pd.date_range("2000-01-01", periods=4)
    target = pd.DataFrame({"A": [0.5, 0.5], "B": [0.5, 0.5]}, index=dates[:2])
    asset = pd.DataFrame(0.0, columns=target.columns, index=dates[1:3])
    rates = pd.Series(0.0, index=asset.index)
    for bad in [target.iloc[:0], target.set_axis(asset.index), target.set_axis(dates[[0, 2]])]:
        with pytest.raises(ValueError, match="opening"):
            funded_period(bad, asset, rates, cost=0.0)
    with pytest.raises(ValueError, match="opening"):
        funded_period(target, asset, rates[::-1], cost=0.0)
    with pytest.raises(ValueError, match="columns"):
        funded_period(target, asset[["B", "A"]], rates, cost=0.0)
    for bad_weight in [-0.1, 0.6, np.nan]:
        with pytest.raises(ValueError, match="unlevered"):
            funded_period(target.assign(A=bad_weight), asset, rates, cost=0.0)
    with pytest.raises(ValueError, match="cost"):
        funded_period(target, asset, rates, cost=1.0)
    with pytest.raises(ValueError, match="cash returns"):
        funded_period(target, asset, rates * np.nan, cost=0.0)


@given(
    fractions=st.lists(st.floats(0, 1), min_size=3, max_size=3),
    moves=st.lists(st.floats(-0.5, 0.5), min_size=3, max_size=3),
    yields=st.lists(st.floats(-0.05, 0.05), min_size=3, max_size=3),
    fee=st.floats(0, 0.05),
)
def test_funded_period_matches_scalar_trade_cashflows(
    fractions: list[float], moves: list[float], yields: list[float], fee: float
) -> None:
    dates = pd.date_range("2001-01-01", periods=4)
    target = pd.DataFrame({"A": fractions}, index=dates[:-1])
    asset = pd.DataFrame({"A": moves}, index=dates[1:])
    rates = pd.Series(yields, index=dates[1:])
    result = funded_period(target, asset, rates, cost=fee)
    # Independent one-security solution: buy and sell branches have opposite fee signs.
    stock, cash, gross, turnover = 0.0, 1.0, 1.0, 0.0
    for step, w, r, y in zip(result.steps, fractions, moves, yields, strict=True):
        gap = w * (cash + stock) - stock
        trade = gap / (1 + w * fee if gap >= 0 else 1 - w * fee)
        turnover += abs(trade)
        cash = (cash - trade - abs(trade) * fee) * (1 + y)
        stock = (stock + trade) * (1 + r)
        gross *= 1 + w * r + (1 - w) * y
        assert step.opening == pytest.approx(step.fee + step.invested + step.cash, abs=1e-12)
        assert step.close == pytest.approx(cash + stock, abs=1e-12)
    assert result.turnover == pytest.approx(turnover + stock, abs=1e-12)
    assert result.fees == pytest.approx((turnover + stock) * fee, abs=1e-12)
    assert result.net_return == pytest.approx(cash + stock * (1 - fee) - 1, abs=1e-12)
    assert result.gross_return == pytest.approx(gross - 1, abs=1e-12)
    assert result.net_return <= result.gross_return + 1e-12
    assert -1 <= result.max_drawdown <= 0


def test_funded_period_pure_cash_has_no_sale_or_commissions() -> None:
    dates = pd.date_range("2000-01-01", periods=3)
    target = pd.DataFrame({"A": [0.0, 0.0]}, index=dates[:-1])
    asset = pd.DataFrame({"A": [np.nan, np.nan]}, index=dates[1:])
    rates = pd.Series([0.02, -0.01], index=dates[1:])
    result = funded_period(target, asset, rates, cost=0.001)
    assert result.net_return == pytest.approx(1.02 * 0.99 - 1, abs=1e-12)
    assert result.max_drawdown == pytest.approx(-0.01, abs=1e-12)
    assert result.turnover == result.fees == result.sale == 0.0


def test_funded_period_unrepresentable_wealth_is_refused() -> None:
    dates = pd.date_range("2000-01-01", periods=3)
    target = pd.DataFrame({"A": [1.0, 1.0]}, index=dates[:-1])
    asset = pd.DataFrame({"A": [1e200, 1e200]}, index=dates[1:])
    with np.errstate(over="ignore"), pytest.raises(ValueError, match="wealth"):
        funded_period(target, asset, pd.Series(0.0, index=dates[1:]), cost=0.001)
