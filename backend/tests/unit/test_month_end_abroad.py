"""Ten-year notes abroad in each month's last five days (ADR-544), on made-up yields."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.month_end_abroad import COUNTRIES, START, country_months, look

DAYS = pd.bdate_range("1989-12-01", "2026-10-30")
MONTHS = pd.period_range(START, END, freq="M")
BILLS = pd.Series(0.002, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(1).normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _yields(late: float, seed: int = 0, spread: float = 0.0) -> pd.DataFrame:
    """The ten-year yield falls by `late` points on each of a month's last five days, then returns."""
    month = pd.Series(DAYS.to_period("M"), index=DAYS)
    left = month.groupby(month).cumcount(ascending=False)
    fall = np.where(left < 5, -late * (5.0 - left), 0.0)
    noise = np.random.default_rng(seed).normal(0.0, spread, len(DAYS))
    ten = 4.0 + fall + noise
    return pd.DataFrame({"one_year": 4.0, "nine_year": ten, "ten_year": ten}, index=DAYS)


def test_a_fall_in_yields_over_five_days_pays_ten_years_of_it() -> None:
    months = country_months(_yields(late=0.01)).loc["2000-01":]
    # Ten years less a week, times 0.05 points, less two trades of 0.02 %.
    assert months["gap"].mean() == pytest.approx(0.0005 * 9.98 - 0.0004, abs=2e-5)
    assert months["part"].between(0.15, 0.33).all()


def test_flat_yields_cost_the_two_trades() -> None:
    months = country_months(_yields(late=0.0))
    np.testing.assert_allclose(months["gap"], -0.0004, atol=1e-9)
    np.testing.assert_allclose(months["always"].dropna(), 0.0, atol=1e-9)


def test_a_real_pattern_in_every_country_is_supported() -> None:
    tables = {name: _yields(0.01, seed, 0.01) for seed, name in enumerate(COUNTRIES)}
    result = look(MARKET, BILLS, tables)
    assert result.look.start == "1990-01"
    assert result.look.ideas["month_end_abroad"].supported
    assert all(gain > 0.0 for gain in result.yearly_by_country.values())
    assert result.holds_up


def test_a_pattern_in_two_countries_does_not_hold_up() -> None:
    tables = {
        name: _yields(0.03 if seed < 2 else 0.0, seed, 0.001) for seed, name in enumerate(COUNTRIES)
    }
    result = look(MARKET, BILLS, tables)
    assert result.look.ideas["month_end_abroad"].supported
    assert not result.holds_up


def test_noise_is_not_supported() -> None:
    tables = {name: _yields(0.0, seed, 0.05) for seed, name in enumerate(COUNTRIES)}
    assert not look(MARKET, BILLS, tables).holds_up


def test_missing_months_and_unsorted_days_are_refused() -> None:
    table = _yields(0.0)
    with pytest.raises(ValueError, match="order"):
        country_months(table.iloc[::-1])
    with pytest.raises(ValueError, match="month"):
        country_months(table.drop(table.loc["2005-05"].index))
    with pytest.raises(ValueError, match="countries"):
        look(MARKET, BILLS, {"UK": table})
    late = dict.fromkeys(COUNTRIES, table.loc["1995":])
    with pytest.raises(ValueError, match="start"):
        look(MARKET, BILLS, late)
