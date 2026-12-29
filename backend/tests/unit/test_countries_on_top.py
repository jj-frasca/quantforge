"""Other countries' shares on top of US shares (ADR-546), on made-up returns."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.countries_on_top import (
    END,
    REASONS,
    SIZE,
    START,
    look,
    month_before_last_day,
    positions,
)

MONTHS = pd.period_range("1975-01", END, freq="M")
NAMES = [f"country_{number}" for number in range(9)]
BILLS = pd.Series(0.003, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(1).normal(0.009, 0.045, len(MONTHS)), index=MONTHS)
US_MONTH = pd.Series(np.random.default_rng(2).normal(0.0, 0.04, len(MONTHS)), index=MONTHS)


def _countries(means: np.ndarray, spread: float) -> pd.DataFrame:
    drawn = np.random.default_rng(3).normal(0.0, spread, (len(MONTHS), len(NAMES)))
    return pd.DataFrame(means + drawn, index=MONTHS, columns=NAMES)


def test_the_us_month_leaves_out_its_last_day() -> None:
    days = pd.to_datetime(["2020-01-30", "2020-01-31", "2020-02-27", "2020-02-28", "2020-03-02"])
    found = month_before_last_day(pd.Series([0.01, 0.5, 0.02, 0.5, 0.5], index=days))
    assert found.loc["2020-01"] == pytest.approx(0.01)
    assert found.loc["2020-02"] == pytest.approx(0.02)
    assert pd.Period("2020-03", "M") not in found.index


def test_each_idea_uses_half_of_the_money() -> None:
    chosen = positions(_countries(np.zeros(9), 0.05), BILLS, US_MONTH)
    for idea in REASONS:
        used = chosen[idea].loc[START - 1 : END].abs().sum(axis=1)
        assert used.to_numpy() == pytest.approx(SIZE)
    assert chosen["strong_countries"].loc[START:END].sum(axis=1).to_numpy() == pytest.approx(0.0)


def test_lasting_differences_pay_the_strong_countries() -> None:
    means = np.repeat([0.013, 0.003, -0.007], 3)
    found = look(MARKET, BILLS, _countries(means, 0.002), US_MONTH).ideas["strong_countries"]
    assert found.yearly_vs_market == pytest.approx(12 * 0.25 * 0.02 - 0.001, abs=1e-3)
    assert found.supported


def test_the_newest_month_does_not_count_as_strength() -> None:
    returns = _countries(np.zeros(9), 0.05)
    changed = returns.copy()
    changed.loc["2000-06", NAMES[0]] += 0.9
    before, after = (positions(data, BILLS, US_MONTH) for data in (returns, changed))
    month = pd.Period("2000-06", "M")
    same = before["strong_countries"].loc[month] == after["strong_countries"].loc[month]
    assert same.all()
    assert after["countries_in_trend"].loc[month, NAMES[0]] > 0.0
    for idea in REASONS:
        pd.testing.assert_frame_equal(before[idea].loc[:"2000-05"], after[idea].loc[:"2000-05"])


def test_a_delay_behind_the_us_is_found_and_paid_once() -> None:
    returns = _countries(np.full(9, 0.003), 0.01)
    late = returns.add(0.3 * US_MONTH.shift(1).fillna(0.0), axis=0)
    ideas = look(MARKET, BILLS, late, US_MONTH).ideas
    assert ideas["us_leads"].supported
    assert not look(MARKET, BILLS, returns, US_MONTH).ideas["us_leads"].supported


def test_a_country_joins_when_its_returns_start() -> None:
    returns = _countries(np.zeros(9), 0.05)
    returns.loc[:"1989-12", NAMES[8]] = np.nan
    chosen = positions(returns, BILLS, US_MONTH)
    assert chosen["us_leads"].loc["1990-01", NAMES[8]] != 0.0
    assert np.isnan(chosen["countries_in_trend"].loc["1990-06", NAMES[8]])
    assert chosen["countries_in_trend"].loc["1990-12", NAMES[8]] != 0.0
    look(MARKET, BILLS, returns, US_MONTH)


def test_missing_months_are_refused() -> None:
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, _countries(np.zeros(9), 0.05).drop(MONTHS[40]), US_MONTH)
    hole = _countries(np.zeros(9), 0.05)
    hole.loc["2025-12", NAMES[0]] = np.nan
    with pytest.raises(ValueError, match="no return"):
        look(MARKET, BILLS, hole, US_MONTH)
