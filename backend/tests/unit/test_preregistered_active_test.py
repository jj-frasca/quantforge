import math

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.research.cross_sectional.preregistered_active_test import (
    hac_one_sided_t,
    monthly_active_returns,
    newey_west_lag,
    stationary_bootstrap_p,
)


def test_newey_west_lag_matches_1994_rule() -> None:
    assert newey_west_lag(100) == 4
    assert newey_west_lag(168) == math.floor(4 * (168 / 100) ** (2 / 9))
    assert newey_west_lag(60) == 3


def test_newey_west_lag_rejects_nonpositive() -> None:
    with pytest.raises(ValueError):
        newey_west_lag(0)


def test_hac_t_equals_ordinary_t_at_lag_zero_for_iid_formula() -> None:
    x = np.array([0.01, -0.02, 0.03, 0.005, 0.0, 0.012, -0.004, 0.02])
    result = hac_one_sided_t(x, lag=0)
    expected_se = math.sqrt(np.mean((x - x.mean()) ** 2) / len(x))
    assert result.mean == pytest.approx(x.mean())
    assert result.se == pytest.approx(expected_se)
    assert result.t == pytest.approx(x.mean() / expected_se)
    assert result.df == len(x) - 1


def test_hac_t_bartlett_weights_positive_autocorrelation_widens_se() -> None:
    rng = np.random.default_rng(0)
    e = rng.standard_normal(400)
    x = np.empty(400)
    x[0] = e[0]
    for i in range(1, 400):
        x[i] = 0.6 * x[i - 1] + e[i]
    assert hac_one_sided_t(x, lag=6).se > hac_one_sided_t(x, lag=0).se


def test_hac_one_sided_p_direction() -> None:
    up = hac_one_sided_t(np.array([0.02, 0.03, 0.01, 0.025, 0.015, 0.02]))
    down = hac_one_sided_t(-np.array([0.02, 0.03, 0.01, 0.025, 0.015, 0.02]))
    assert up.p < 0.05
    assert down.p > 0.95


def test_hac_default_lag_is_newey_west_rule() -> None:
    x = np.random.default_rng(1).standard_normal(168)
    assert hac_one_sided_t(x).lag == newey_west_lag(168)


@pytest.mark.parametrize("bad", [np.array([0.1]), np.array([0.1, np.nan, 0.2])])
def test_hac_rejects_short_or_nonfinite(bad: np.ndarray) -> None:
    with pytest.raises(ValueError):
        hac_one_sided_t(bad)


def test_hac_rejects_zero_variance() -> None:
    with pytest.raises(ValueError):
        hac_one_sided_t(np.full(12, 0.01))


def test_bootstrap_p_is_deterministic_for_seed_and_in_unit_interval() -> None:
    x = np.random.default_rng(2).standard_normal(120) * 0.02
    a = stationary_bootstrap_p(x, mean_block=6, n_resamples=500, seed=7)
    b = stationary_bootstrap_p(x, mean_block=6, n_resamples=500, seed=7)
    assert a == b
    assert 0.0 <= a <= 1.0


def test_bootstrap_p_small_for_strong_positive_mean() -> None:
    x = 0.02 + np.random.default_rng(3).standard_normal(120) * 0.01
    assert stationary_bootstrap_p(x, mean_block=6, n_resamples=500, seed=1) < 0.01


def test_bootstrap_rejects_bad_block() -> None:
    with pytest.raises(ValueError):
        stationary_bootstrap_p(np.ones(10) * 0.01 + np.arange(10) * 1e-3, mean_block=0)


@settings(max_examples=40, deadline=None)
@given(
    shift=st.floats(min_value=-0.05, max_value=0.05, allow_nan=False),
    seed=st.integers(min_value=0, max_value=10_000),
)
def test_hac_t_is_location_equivariant_in_mean(shift: float, seed: int) -> None:
    x = np.random.default_rng(seed).standard_normal(48) * 0.02
    base = hac_one_sided_t(x)
    moved = hac_one_sided_t(x + shift)
    assert moved.se == pytest.approx(base.se, rel=1e-9)
    assert moved.mean == pytest.approx(base.mean + shift, abs=1e-12)


def _daily(start: str, end: str, value: float) -> pd.Series:
    idx = pd.bdate_range(start, end)
    return pd.Series(value, index=idx)


def test_monthly_active_returns_compounds_each_leg_and_differences() -> None:
    sessions = pd.bdate_range("2020-01-01", "2020-03-31")
    book = pd.Series(0.001, index=sessions)
    ew = pd.Series(0.0005, index=sessions)
    out = monthly_active_returns(book, ew, sessions)
    jan = sessions[sessions.month == 1]
    expected = (1.001 ** len(jan) - 1) - (1.0005 ** len(jan) - 1)
    assert out.iloc[0] == pytest.approx(expected)
    assert len(out) == 3


def test_monthly_active_returns_drops_partial_months() -> None:
    sessions = pd.bdate_range("2020-01-01", "2020-04-30")
    book = _daily("2020-01-15", "2020-04-10", 0.001)
    ew = _daily("2020-01-15", "2020-04-10", 0.0)
    out = monthly_active_returns(book, ew, sessions)
    assert [d.month for d in out.index] == [2, 3]


def test_monthly_active_returns_rejects_misaligned_legs() -> None:
    sessions = pd.bdate_range("2020-01-01", "2020-02-28")
    book = pd.Series(0.001, index=sessions)
    ew = pd.Series(0.001, index=sessions[1:])
    with pytest.raises(ValueError):
        monthly_active_returns(book, ew, sessions)


def test_null_series_shapes_and_zero_mean_scale() -> None:
    from app.research.cross_sectional.preregistered_active_test import null_active_series

    for innovation in ("t5", "garch"):
        x = null_active_series(m=168, phi=0.2, innovation=innovation, reps=200, seed=3)
        assert x.shape == (200, 168)
        assert np.isfinite(x).all()
        assert abs(float(x.mean())) < 0.05


def test_null_series_rejects_unknown_innovation() -> None:
    from app.research.cross_sectional.preregistered_active_test import null_active_series

    with pytest.raises(ValueError):
        null_active_series(m=60, phi=0.0, innovation="cauchy", reps=10, seed=0)


def test_vectorised_hac_matches_scalar() -> None:
    from app.research.cross_sectional.preregistered_active_test import hac_t_rows

    x = np.random.default_rng(4).standard_normal((5, 60))
    rows = hac_t_rows(x, lag=newey_west_lag(60))
    for i in range(5):
        assert rows[i] == pytest.approx(hac_one_sided_t(x[i]).t)


def test_hac_size_calibration_iid_gaussian_near_nominal() -> None:
    from app.research.cross_sectional.preregistered_active_test import hac_size_calibration

    grid = hac_size_calibration(m=168, phis=(0.0,), innovations=("t5",), reps=4000, seed=11)
    size = grid[(0.0, "t5")]
    assert 0.03 < size < 0.075


def test_hac_rejects_negative_lag() -> None:
    with pytest.raises(ValueError):
        hac_one_sided_t(np.array([0.01, 0.02, -0.01]), lag=-1)


def test_bootstrap_rejects_nonpositive_resamples() -> None:
    with pytest.raises(ValueError):
        stationary_bootstrap_p(np.array([0.01, 0.02, -0.01]), n_resamples=0)


def test_bootstrap_tolerates_constant_resamples() -> None:
    # Two observations with a long block: some resamples are constant and score t* = 0.
    p = stationary_bootstrap_p(np.array([0.01, 0.03]), mean_block=50, n_resamples=200, seed=0)
    assert 0.0 < p <= 1.0


def test_monthly_active_returns_rejects_off_calendar_and_nonfinite() -> None:
    sessions = pd.bdate_range("2020-01-01", "2020-01-31")
    off = pd.Series(0.0, index=pd.DatetimeIndex(["2020-02-03"]))
    with pytest.raises(ValueError):
        monthly_active_returns(off, off, sessions)
    bad = pd.Series([np.nan] * len(sessions), index=sessions)
    with pytest.raises(ValueError):
        monthly_active_returns(bad, bad, sessions)


def test_null_series_rejects_explosive_phi() -> None:
    from app.research.cross_sectional.preregistered_active_test import null_active_series

    with pytest.raises(ValueError):
        null_active_series(m=60, phi=1.0, innovation="t5", reps=10, seed=0)


def test_stationary_indices_match_block_structure() -> None:
    from app.research.cross_sectional.preregistered_active_test import stationary_indices

    rng = np.random.default_rng(5)
    idx = stationary_indices(rng, reps=50, n=40, mean_block=6.0)
    assert idx.shape == (50, 40)
    assert ((idx >= 0) & (idx < 40)).all()
    steps = (idx[:, 1:] - idx[:, :-1]) % 40
    assert (steps == 1).mean() > 0.7


def test_bootstrap_warp_speed_calibration_iid_near_nominal() -> None:
    from app.research.cross_sectional.preregistered_active_test import (
        bootstrap_size_calibration,
    )

    grid = bootstrap_size_calibration(m=120, phis=(0.0,), innovations=("t5",), reps=4000, seed=9)
    assert 0.03 < grid[(0.0, "t5")] < 0.075
