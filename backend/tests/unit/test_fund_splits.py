"""Splits found from the share counts of index funds (ADR-475)."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.fund_splits import find_split, share_factors


def _fund(count: int = 60, shares: float = 1000.0) -> dict[str, list[float]]:
    return {f"C{i}": [shares + i] for i in range(count)}


def test_factor_removes_the_funds_own_growth() -> None:
    later = {k: [v[0] * 1.1] for k, v in _fund().items()}
    later["C3"] = [1003 * 1.1 * 2]
    factors = share_factors(_fund(), later)
    assert factors["C3"] == pytest.approx(2)
    assert factors["C4"] == pytest.approx(1)


def test_a_fund_with_too_few_common_holdings_gives_no_factor() -> None:
    assert share_factors(_fund(49), _fund(49)) == {}


def test_rows_of_several_funds_are_paired_by_size() -> None:
    earlier = {f"C{i}": [5000.0, 100.0] for i in range(60)}
    later = {f"C{i}": [300.0, 5000.0] for i in range(60)}
    later["C0"] = [600.0, 10000.0]
    assert share_factors(earlier, later)["C0"] == pytest.approx(2)


def test_a_class_whose_row_count_changed_is_not_used() -> None:
    later = _fund()
    later["C0"] = [1000.0, 50.0]
    factors = share_factors(_fund(), later)
    assert "C0" not in factors
    assert "C1" in factors


@given(
    ratio=st.sampled_from([2, 3, 4, 10, 20, 1 / 2, 1 / 4, 1 / 8]),
    drift=st.floats(0.9, 1.1),
    noise=st.lists(st.floats(0.97, 1.03), min_size=2, max_size=8),
)
def test_whole_ratios_are_found_despite_market_moves(
    ratio: float, drift: float, noise: list[float]
) -> None:
    factors = {f"f{i}": ratio * n for i, n in enumerate(noise)}
    split = find_split(factors, price_change=drift / ratio)
    assert split is not None
    assert split.ratio == pytest.approx(ratio)
    assert split.status == "accepted"
    assert split.families == tuple(sorted(factors))


@given(st.floats(0.3, 3.0))
def test_no_split_when_share_counts_did_not_move(price_change: float) -> None:
    assert find_split({"a": 1.0, "b": 1.01, "c": 0.99}, price_change) is None


def test_a_share_issue_without_a_price_move_is_not_a_split() -> None:
    assert find_split({"a": 1.5, "b": 1.5, "c": 1.5}, price_change=0.98) is None


def test_one_family_is_not_enough() -> None:
    assert find_split({"a": 2.0}, price_change=0.5) is None


def test_small_ratios_need_review() -> None:
    split = find_split({"a": 1.5, "b": 1.49}, price_change=0.67)
    assert split is not None
    assert (split.ratio, split.status) == (1.5, "review")


def test_one_family_in_four_may_dissent_but_not_one_in_three() -> None:
    factors = {"a": 2.0, "b": 2.0, "c": 2.0, "d": 0.97}
    assert find_split(factors, 0.5) is not None
    del factors["c"]
    assert find_split(factors, 0.5) is None


def test_the_ratio_nearest_the_share_counts_wins() -> None:
    split = find_split({"a": 3.0, "b": 3.02}, price_change=0.36)
    assert split is not None
    assert split.ratio == 3


def test_scattered_factors_are_not_a_split() -> None:
    """A merger paid in shares moves each fund's count by a different amount."""
    factors = {"a": 2.0, "b": 1.95, "c": 1.6, "d": 1.5, "e": 1.7}
    assert find_split(factors, 0.6) is None
