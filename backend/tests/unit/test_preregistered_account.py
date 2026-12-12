import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.research.cross_sectional.preregistered_account import (
    TerminalEvent,
    annual_buy_and_hold_returns,
)

DATES = pd.bdate_range("2020-01-01", periods=6)


def _prices(a: list[float], b: list[float]) -> pd.DataFrame:
    return pd.DataFrame({"A": a, "B": b}, index=DATES[: len(a)])


def _ended(symbol: str, last: int) -> dict[str, TerminalEvent]:
    return {symbol: TerminalEvent(last_close=DATES[last], delisting_return=None)}


def test_account_formation_day_charges_initial_turnover_only() -> None:
    prices = _prices([10, 11, 12], [10, 10, 10])
    out = annual_buy_and_hold_returns(prices, [(DATES[0], ["A", "B"])], cost_rate=0.001)
    assert out.index[0] == DATES[0]
    assert out.iloc[0] == pytest.approx(-0.001)


def test_account_drifts_between_formations_without_rebalancing() -> None:
    prices = _prices([10, 11, 12.1], [10, 10, 10])
    out = annual_buy_and_hold_returns(prices, [(DATES[0], ["A", "B"])], cost_rate=0.0)
    assert out.iloc[1] == pytest.approx(0.05)
    # day 2: A weight drifted to 11/21; A returns 10%, B 0%.
    assert out.iloc[2] == pytest.approx(11 / 21 * 0.1)


def test_account_rebalance_charges_turnover_against_drifted_weights() -> None:
    prices = _prices([10, 20, 20], [10, 10, 10])
    out = annual_buy_and_hold_returns(
        prices, [(DATES[0], ["A", "B"]), (DATES[1], ["A", "B"])], cost_rate=0.01
    )
    drifted_a = 20 / 30
    turnover = abs(0.5 - drifted_a) + abs(0.5 - (1 - drifted_a))
    assert out.iloc[1] == pytest.approx(0.5 - turnover * 0.01)


def test_account_new_formation_replaces_holdings() -> None:
    prices = _prices([10, 10, 10, 20], [10, 10, 10, 10])
    out = annual_buy_and_hold_returns(prices, [(DATES[0], ["A"]), (DATES[2], ["B"])], cost_rate=0.0)
    assert out.iloc[3] == pytest.approx(0.0)


def test_account_delisting_without_return_freezes_value_then_reinvests() -> None:
    prices = pd.DataFrame({"A": [10, 12, np.nan, np.nan], "B": [10, 10, 11, 12.1]}, index=DATES[:4])
    out = annual_buy_and_hold_returns(
        prices, [(DATES[0], ["A", "B"])], cost_rate=0.0, terminal_events=_ended("A", 1)
    )
    w_a = 12 / 22
    assert out.iloc[2] == pytest.approx((1 - w_a) * 0.1)
    assert out.iloc[3] == pytest.approx(0.1)


def test_account_delisting_return_applies_on_day_after_last_close() -> None:
    prices = pd.DataFrame({"A": [10, 10, np.nan], "B": [10, 10, 10]}, index=DATES[:3])
    out = annual_buy_and_hold_returns(
        prices,
        [(DATES[0], ["A", "B"])],
        cost_rate=0.0,
        terminal_events={"A": TerminalEvent(last_close=DATES[1], delisting_return=-0.3)},
    )
    assert out.iloc[2] == pytest.approx(0.5 * -0.3)


def test_account_delisting_return_after_ordinary_move_compounds_once() -> None:
    # QF-ADR454-ONE-PAYOUT-01: last traded +10%, then a separate +25% payout = +37.5% at the
    # security, and the payout is never applied again on later missing sessions.
    prices = pd.DataFrame({"A": [10, 11, np.nan, np.nan], "B": [10, 10, 10, 11]}, index=DATES[:4])
    out = annual_buy_and_hold_returns(
        prices,
        [(DATES[0], ["A", "B"])],
        cost_rate=0.0,
        terminal_events={"A": TerminalEvent(last_close=DATES[1], delisting_return=0.25)},
    )
    wealth_after_payout = float((1.0 + out.iloc[:3]).prod())
    assert wealth_after_payout == pytest.approx(0.5 * 1.1 * 1.25 + 0.5 * 1.0)
    assert out.iloc[3] == pytest.approx(0.1)


def test_account_forced_sale_is_charged() -> None:
    prices = pd.DataFrame({"A": [10, 10, np.nan], "B": [10, 10, 10]}, index=DATES[:3])
    out = annual_buy_and_hold_returns(
        prices, [(DATES[0], ["A", "B"])], cost_rate=0.01, terminal_events=_ended("A", 1)
    )
    # A (weight 0.5) sold and reinvested: one-way turnover 2 * 0.5.
    assert out.iloc[2] == pytest.approx(-1.0 * 0.01)


def test_account_all_holdings_delisted_holds_cash() -> None:
    prices = pd.DataFrame({"A": [10, 10, np.nan, np.nan], "B": [10, 10, 10, 11]}, index=DATES[:4])
    out = annual_buy_and_hold_returns(
        prices, [(DATES[0], ["A"])], cost_rate=0.0, terminal_events=_ended("A", 1)
    )
    assert out.iloc[2] == 0.0
    assert out.iloc[3] == 0.0


def test_account_rejects_symbol_without_formation_price() -> None:
    prices = pd.DataFrame({"A": [np.nan, 10], "B": [10, 10]}, index=DATES[:2])
    with pytest.raises(ValueError):
        annual_buy_and_hold_returns(prices, [(DATES[0], ["A", "B"])], cost_rate=0.0)


@pytest.mark.parametrize(
    "formations",
    [
        [],
        [(pd.Timestamp("2019-01-01"), ["A"])],
        [(DATES[1], ["A"]), (DATES[0], ["B"])],
        [(DATES[0], [])],
        [(DATES[0], ["A", "A"])],
    ],
)
def test_account_rejects_bad_formations(formations: list[tuple[pd.Timestamp, list[str]]]) -> None:
    prices = _prices([10, 11, 12], [10, 10, 10])
    with pytest.raises(ValueError):
        annual_buy_and_hold_returns(prices, formations, cost_rate=0.0)


def test_account_rejects_negative_cost() -> None:
    with pytest.raises(ValueError):
        annual_buy_and_hold_returns(
            _prices([10, 11], [10, 10]), [(DATES[0], ["A"])], cost_rate=-0.1
        )


@settings(max_examples=40, deadline=None)
@given(
    seed=st.integers(min_value=0, max_value=10_000),
    cost=st.floats(min_value=1e-4, max_value=0.01),
)
def test_account_costs_always_reduce_returns(seed: int, cost: float) -> None:
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2020-01-01", periods=30)
    prices = pd.DataFrame(
        100 * np.cumprod(1 + rng.normal(0, 0.02, size=(30, 4)), axis=0),
        index=idx,
        columns=["A", "B", "C", "D"],
    )
    formations = [(idx[0], ["A", "B"]), (idx[15], ["C", "D", "A"])]
    gross = annual_buy_and_hold_returns(prices, formations, cost_rate=0.0)
    net = annual_buy_and_hold_returns(prices, formations, cost_rate=cost)
    assert (net <= gross + 1e-15).all()
    assert net.sum() < gross.sum()


def test_account_total_loss_refuses() -> None:
    prices = pd.DataFrame({"A": [10, np.nan], "B": [10, 10]}, index=DATES[:2])
    with pytest.raises(ValueError):
        annual_buy_and_hold_returns(
            prices,
            [(DATES[0], ["A"])],
            cost_rate=0.0,
            terminal_events={"A": TerminalEvent(last_close=DATES[0], delisting_return=-1.0)},
        )


def test_account_intermittent_gap_without_terminal_event_refuses() -> None:
    prices = pd.DataFrame({"A": [10, np.nan, 11], "B": [10, 10, 10]}, index=DATES[:3])
    with pytest.raises(ValueError, match="unexplained missing close"):
        annual_buy_and_hold_returns(prices, [(DATES[0], ["A", "B"])], cost_rate=0.0)


def test_account_terminal_truncation_without_event_refuses() -> None:
    prices = pd.DataFrame({"A": [10, 10, np.nan], "B": [10, 10, 10]}, index=DATES[:3])
    with pytest.raises(ValueError, match="unexplained missing close"):
        annual_buy_and_hold_returns(prices, [(DATES[0], ["A", "B"])], cost_rate=0.0)


def test_account_terminal_event_on_wrong_date_refuses() -> None:
    prices = pd.DataFrame({"A": [10, 10, np.nan], "B": [10, 10, 10]}, index=DATES[:3])
    with pytest.raises(ValueError, match="unexplained missing close"):
        annual_buy_and_hold_returns(
            prices, [(DATES[0], ["A", "B"])], cost_rate=0.0, terminal_events=_ended("A", 2)
        )


def test_account_price_after_terminal_event_refuses() -> None:
    prices = pd.DataFrame({"A": [10, 10, np.nan, 11], "B": [10, 10, 10, 10]}, index=DATES[:4])
    with pytest.raises(ValueError, match="after its terminal event"):
        annual_buy_and_hold_returns(
            prices, [(DATES[0], ["A", "B"])], cost_rate=0.0, terminal_events=_ended("A", 1)
        )
