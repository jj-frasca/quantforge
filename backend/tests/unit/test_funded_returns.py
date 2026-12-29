"""Costs come out of the portfolio, and nothing unknown is treated as zero."""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.lab.funded_returns import after_costs, funded_returns

COST = 0.001


def test_known_costs() -> None:
    def left(held: list[float], target: list[float]) -> float:
        return after_costs(np.array(held), np.array(target), COST)

    assert left([0.0], [1.0]) == pytest.approx(1.0 / 1.001, abs=1e-14)
    assert left([2.0 / 3.0, 1.0 / 3.0], [0.6, 0.4]) == pytest.approx(0.999866639995, abs=1e-12)
    assert left([0.5], [0.5]) == pytest.approx(1.0, abs=1e-14)
    assert left([0.5], [0.0]) == pytest.approx(0.9995, abs=1e-14)


def test_a_first_purchase_is_paid_before_it_earns() -> None:
    net, traded = funded_returns(np.array([[0.2]]), np.array([[1.0]]), COST)
    assert net[0] == pytest.approx(1.2 / 1.001 - 1.0, abs=1e-14)
    assert traded[0] == pytest.approx(1.0 / 1.001, abs=1e-14)


def test_nothing_is_traded_when_nothing_moves() -> None:
    net, traded = funded_returns(np.zeros((3, 2)), np.full((3, 2), 0.5), COST)
    assert net[1:] == pytest.approx([0.0, 0.0], abs=1e-14)
    assert traded[1:] == pytest.approx([0.0, 0.0], abs=1e-14)


def test_only_a_held_asset_needs_a_return() -> None:
    returns = np.array([[0.0, 0.01], [np.nan, 0.1]])
    net, _ = funded_returns(returns, np.array([[0.5, 0.5], [0.0, 1.0]]), 0.0)
    assert net[1] == pytest.approx(0.1)
    with pytest.raises(ValueError, match="no usable return"):
        funded_returns(returns, np.full((2, 2), 0.5), 0.0)


@pytest.mark.parametrize(
    ("returns", "weights", "cost", "message"),
    [
        ([[0.0]], [[1.1]], COST, "borrowing"),
        ([[0.0]], [[-0.1]], COST, "long-only"),
        ([[0.0]], [[np.nan]], COST, "finite"),
        ([[-1.5]], [[1.0]], COST, "no usable return"),
        ([[-1.0]], [[1.0]], COST, "worth nothing"),
        ([[0.0]], [[1.0]], 1.0, "below 1"),
        ([[0.0, 0.0]], [[1.0]], COST, "must match"),
    ],
)
def test_impossible_inputs_are_refused(
    returns: list[list[float]], weights: list[list[float]], cost: float, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        funded_returns(np.array(returns), np.array(weights), cost)


parts = st.lists(st.floats(0.0, 1.0), min_size=3, max_size=3).map(
    lambda raw: np.array(raw) / max(sum(raw), 1.0)
)


@given(held=parts, target=parts, cost=st.floats(0.0, 0.05))
def test_money_is_neither_created_nor_lost(
    held: np.ndarray, target: np.ndarray, cost: float
) -> None:
    left = after_costs(held, target, cost)
    assert 0.0 < left <= 1.0
    assert left + cost * np.abs(left * target - held).sum() == pytest.approx(1.0, abs=1e-12)
