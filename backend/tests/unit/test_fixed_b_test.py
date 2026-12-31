"""The fixed-b Newey-West test proposed for ADR-480 (FINDING-401), on synthetic data only."""

import math

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.research.cross_sectional.fixed_b_test import (
    FixedBReference,
    UndefinedTestError,
    fixed_b_lag,
    fixed_b_reference,
    fixed_b_size_calibration,
    fixed_b_test,
)
from app.research.cross_sectional.preregistered_active_test import hac_one_sided_t

REFERENCE = fixed_b_reference(120, draws=20_000, seed=1)


def test_lag_is_the_published_rule_fixed_in_finding_401() -> None:
    assert fixed_b_lag(180) == math.ceil(1.3 * math.sqrt(180)) - 1 == 17


def test_the_registered_critical_value_agrees_with_finding_401() -> None:
    reference = fixed_b_reference(180, seed=454)
    assert reference.abs_t.size == 400_000
    assert reference.critical(0.05) == pytest.approx(1.8370, abs=0.012)


def test_reference_is_reproducible_and_depends_on_the_seed() -> None:
    again = fixed_b_reference(120, draws=20_000, seed=1)
    assert again.abs_t.tobytes() == REFERENCE.abs_t.tobytes()
    other = fixed_b_reference(120, draws=20_000, seed=2)
    assert other.abs_t.tobytes() != REFERENCE.abs_t.tobytes()


def test_p_value_counts_both_tails_of_a_symmetric_reference() -> None:
    reference = FixedBReference(m=3, lag=1, abs_t=np.array([1.0, 2.0, 3.0]))
    assert reference.p(2.5) == pytest.approx(2 / 8)
    assert reference.p(-2.5) == pytest.approx(6 / 8)
    assert reference.p(9.0) == pytest.approx(1 / 8)


@settings(max_examples=60, deadline=None)
@given(
    mean=st.floats(min_value=-0.5, max_value=0.5),
    seed=st.integers(0, 10_000),
    alpha=st.sampled_from([0.05, 0.05 / 3, 0.2]),
)
def test_rejection_and_critical_value_agree(mean: float, seed: int, alpha: float) -> None:
    x = mean + np.random.default_rng(seed).standard_normal(120)
    result = fixed_b_test(x, REFERENCE)
    assert 0.0 < result.p < 1.0
    assert (result.p < alpha) == (result.t > REFERENCE.critical(alpha))


@settings(max_examples=30, deadline=None)
@given(scale=st.floats(min_value=1e-4, max_value=1e3), seed=st.integers(0, 10_000))
def test_p_does_not_depend_on_the_unit_and_mirrors_under_sign(scale: float, seed: int) -> None:
    x = 0.1 + np.random.default_rng(seed).standard_normal(120)
    base = fixed_b_test(x, REFERENCE)
    assert fixed_b_test(scale * x, REFERENCE).t == pytest.approx(base.t, rel=1e-9)
    assert fixed_b_test(-x, REFERENCE).p == pytest.approx(1.0 - base.p)


def test_statistic_is_the_shared_hac_t_at_the_longer_lag() -> None:
    x = np.random.default_rng(4).standard_normal(120)
    result = fixed_b_test(x, REFERENCE)
    shared = hac_one_sided_t(x, lag=REFERENCE.lag)
    assert (result.mean, result.se, result.t) == (shared.mean, shared.se, shared.t)


@pytest.mark.parametrize("noise", [0.0, 1e-17], ids=["constant", "rounding_noise"])
def test_a_series_without_variation_has_no_test(noise: float) -> None:
    x = 0.001 + noise * np.random.default_rng(0).standard_normal(120)
    with pytest.raises(UndefinedTestError):
        fixed_b_test(x, REFERENCE)


def test_a_series_of_another_length_or_with_a_gap_is_an_error_not_an_undefined_test() -> None:
    x = np.random.default_rng(0).standard_normal(121)
    with pytest.raises(ValueError, match="length") as length:
        fixed_b_test(x, REFERENCE)
    assert not isinstance(length.value, UndefinedTestError)
    x = x[:120]
    x[3] = np.nan
    with pytest.raises(ValueError, match="finite") as gap:
        fixed_b_test(x, REFERENCE)
    assert not isinstance(gap.value, UndefinedTestError)


def test_calibration_covers_the_registered_grid_near_the_nominal_size() -> None:
    grid = fixed_b_size_calibration(REFERENCE, reps=4_000, seed=454)
    assert set(grid) == {(phi, i) for phi in (0.0, 0.2, 0.4) for i in ("t5", "garch")}
    assert all(0.03 < size < 0.075 for size in grid.values())
