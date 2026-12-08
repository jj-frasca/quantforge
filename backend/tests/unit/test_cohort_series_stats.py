"""ADR-448: per-cohort net return (forward-fill delisting rule) and the sign-flip aggregate."""

import itertools
import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.cross_sectional import cohort_series_stats as stats

C = 0.001


def test_net_return_buy_and_hold_with_costs() -> None:
    closes = {"A": [10.0, 11.0, 12.0], "B": [20.0, 20.0, 18.0]}
    expected = 0.5 * (1 - C) / (1 + C) * (12.0 / 10.0) + 0.5 * (1 - C) / (1 + C) * (18.0 / 20.0)
    assert stats.net_value(closes, C) == pytest.approx(expected)


def test_delisted_name_is_held_at_last_close() -> None:
    closes: dict[str, list[float | None]] = {"A": [10.0, 15.0, None], "B": [10.0, 10.0, 10.0]}
    expected = 0.5 * (1 - C) / (1 + C) * 1.5 + 0.5 * (1 - C) / (1 + C) * 1.0
    assert stats.net_value(closes, C) == pytest.approx(expected)


def test_gap_then_resume_uses_resumed_exit() -> None:
    closes = {"A": [10.0, None, 12.0]}
    assert stats.net_value(closes, C) == pytest.approx((1 - C) / (1 + C) * 1.2)


def test_missing_entry_close_is_cash_without_cost() -> None:
    closes: dict[str, list[float | None]] = {"A": [None, 15.0, 20.0], "B": [10.0, 10.0, 10.0]}
    expected = 0.5 * 1.0 + 0.5 * (1 - C) / (1 + C) * 1.0
    assert stats.net_value(closes, C) == pytest.approx(expected)


def test_net_value_rejects_empty_and_nonpositive() -> None:
    with pytest.raises(ValueError, match="empty"):
        stats.net_value({}, C)
    with pytest.raises(ValueError, match="positive"):
        stats.net_value({"A": [10.0, 0.0]}, C)
    with pytest.raises(ValueError, match="length"):
        stats.net_value({"A": [10.0, 11.0], "B": [10.0]}, C)


def test_excess_is_cohort_minus_eligible() -> None:
    cohort = {"A": [10.0, 12.0]}
    eligible = {"A": [10.0, 12.0], "B": [10.0, 10.0]}
    expected = stats.net_value(cohort, C) - stats.net_value(eligible, C)
    assert stats.excess(cohort, eligible, C) == pytest.approx(expected)


def test_sign_flip_all_positive_reaches_minimum_p() -> None:
    result = stats.sign_flip_test([0.01, 0.02, 0.03, 0.01, 0.02, 0.04])
    assert result.p_value == pytest.approx(1 / 64)
    assert result.n == 6
    assert result.mean == pytest.approx(0.13 / 6)


def test_sign_flip_matches_brute_force() -> None:
    xs = [0.02, -0.01, 0.03, 0.005, -0.02, 0.01, 0.015]
    observed = sum(xs) / len(xs)
    flips = [
        sum(s * x for s, x in zip(signs, xs, strict=True)) / len(xs)
        for signs in itertools.product((1, -1), repeat=len(xs))
    ]
    expected = sum(m >= observed - 1e-15 for m in flips) / len(flips)
    assert stats.sign_flip_test(xs).p_value == pytest.approx(expected)


def test_sign_flip_requires_at_least_one_value_and_finite() -> None:
    with pytest.raises(ValueError, match="empty"):
        stats.sign_flip_test([])
    with pytest.raises(ValueError, match="finite"):
        stats.sign_flip_test([0.01, math.nan])


def test_upper_bound_brackets_the_mean() -> None:
    xs = [0.02, -0.01, 0.03, 0.005, -0.02, 0.01, 0.015, 0.0]
    result = stats.sign_flip_test(xs)
    assert result.upper_95 > result.mean
    shifted = stats.sign_flip_test([x - result.upper_95 - 1e-9 for x in xs])
    assert shifted.p_lower <= 0.05


def test_aggregate_verdicts() -> None:
    assert stats.aggregate([0.01] * 5).verdict == "INCONCLUSIVE"
    assert stats.aggregate([0.03, 0.02, 0.04, 0.01, 0.02, 0.05, 0.03, 0.02]).verdict == "PASS"
    assert stats.aggregate([0.01, -0.02, 0.0, 0.01, -0.01, 0.02]).verdict == "FAIL"


@given(st.lists(st.floats(min_value=-0.5, max_value=0.5), min_size=1, max_size=10))
def test_sign_flip_p_is_a_valid_probability(xs: list[float]) -> None:
    result = stats.sign_flip_test(xs)
    assert 1 / 2 ** len(xs) - 1e-12 <= result.p_value <= 1.0


@given(
    st.lists(st.floats(min_value=-0.5, max_value=0.5), min_size=1, max_size=8),
    st.floats(min_value=0.0, max_value=0.2),
)
def test_raising_every_excess_never_raises_p(xs: list[float], shift: float) -> None:
    assert (
        stats.sign_flip_test([x + shift for x in xs]).p_value
        <= stats.sign_flip_test(xs).p_value + 1e-12
    )


@given(
    st.dictionaries(
        st.sampled_from("ABCDEF"),
        st.lists(st.floats(min_value=1.0, max_value=1000.0), min_size=3, max_size=3),
        min_size=1,
    ),
    st.floats(min_value=0.0, max_value=0.01),
)
def test_costs_always_reduce_value(closes: dict[str, list[float]], cost: float) -> None:
    frictionless = stats.net_value(dict(closes), 0.0)
    assert stats.net_value(dict(closes), cost) <= frictionless + 1e-12


def test_sample_skewness_given_symmetric_sample_returns_zero() -> None:
    assert stats.sample_skewness([-0.02, -0.01, 0.0, 0.01, 0.02, 0.0]) == pytest.approx(0.0)


def test_sample_skewness_given_rare_large_loss_returns_negative() -> None:
    assert stats.sample_skewness([0.01] * 7 + [-0.10]) < -1.0


def test_sample_skewness_given_constant_or_short_sample_raises_value_error() -> None:
    with pytest.raises(ValueError):
        stats.sample_skewness([0.01] * 6)
    with pytest.raises(ValueError):
        stats.sample_skewness([0.01])


def test_size_disclosure_given_excesses_reports_findings_372_373() -> None:
    xs = [0.01, -0.02, 0.0, 0.01, -0.01, 0.02]
    disclosure = stats.size_disclosure(xs)
    assert disclosure.nominal_size == pytest.approx(3 / 64)
    assert disclosure.negative_skew_size == pytest.approx(0.061)
    assert disclosure.positive_skew_size_range == (0.028, 0.039)
    assert disclosure.sample_skewness == pytest.approx(stats.sample_skewness(xs))


@given(
    st.lists(st.floats(min_value=-0.5, max_value=0.5), min_size=3, max_size=16),
    st.floats(min_value=0.01, max_value=100.0),
)
def test_sample_skewness_is_scale_invariant_and_flips_with_sign(
    xs: list[float], scale: float
) -> None:
    if max(xs) - min(xs) < 1e-6:
        return
    base = stats.sample_skewness(xs)
    assert stats.sample_skewness([x * scale for x in xs]) == pytest.approx(base, abs=1e-6)
    assert stats.sample_skewness([-x for x in xs]) == pytest.approx(-base, abs=1e-9)


def test_power_reading_given_fail_reports_finding_374_not_informative() -> None:
    result = stats.aggregate([-0.01, 0.01, -0.02, 0.0, 0.01, -0.01, 0.0, -0.01])
    assert result.verdict == "FAIL"
    reading = stats.power_reading(result)
    assert reading.power == pytest.approx(0.085)
    assert reading.power_clean == pytest.approx(0.084)
    assert reading.power_recent == pytest.approx(0.079)
    assert reading.mde == pytest.approx(0.028)
    assert reading.sentence == (
        "not informative against a premium of the post-2000 historical size (power 0.085)"
    )


def test_power_reading_given_pass_or_inconclusive_has_no_fail_sentence() -> None:
    passing = stats.aggregate([0.03] * 8)
    assert passing.verdict == "PASS"
    assert stats.power_reading(passing).sentence is None
    assert stats.power_reading(stats.aggregate([0.01] * 3)).sentence is None
