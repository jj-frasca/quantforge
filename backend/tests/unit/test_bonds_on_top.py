"""Treasury notes on top of shares: returns from yields, choices known in time, one look (ADR-535)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.lab.bonds_on_top import REASONS, look, note_returns, shares

MONTHS = pd.period_range("1961-06", "2026-10", freq="M")


def _yields(level: float | np.ndarray = 4.0, slope: float = 0.5) -> pd.DataFrame:
    five = pd.Series(level, index=MONTHS, dtype=float)
    return pd.DataFrame({"one_year": five - slope, "four_year": five, "five_year": five})


def _shares_and_bills(yearly: float = 0.02) -> tuple[pd.Series, pd.Series]:
    noise = np.random.default_rng(4).normal(0.0, 0.04, len(MONTHS))
    bills = pd.Series(yearly / 12.0, index=MONTHS)
    return pd.Series(noise - noise.mean() + 0.008, index=MONTHS), bills


@given(st.floats(min_value=-1.0, max_value=15.0))
def test_a_flat_unchanged_curve_pays_its_yield(level: float) -> None:
    returns = note_returns(_yields(level)).dropna()
    assert np.allclose(returns, np.expm1(level / 1200.0))


def test_a_rising_yield_costs_about_its_length() -> None:
    yields = _yields()
    yields.loc["2000-01":, ["four_year", "five_year"]] += 1.0
    returns = note_returns(yields)
    assert returns.loc["2000-01"] == pytest.approx(
        np.expm1(0.04 / 12.0 - 0.01 * (5.0 - 1.0 / 12.0))
    )
    assert returns.loc["1999-12"] == pytest.approx(np.expm1(0.04 / 12.0))


def test_the_note_is_sold_between_the_four_and_five_year_yields() -> None:
    yields = _yields()
    yields["four_year"] = 3.0
    expected = np.expm1(5.0 * 0.04 - (5.0 - 1.0 / 12.0) * (0.04 - 0.01 / 12.0))
    assert np.allclose(note_returns(yields).dropna(), expected)


def test_choices_use_only_what_was_known() -> None:
    rng = np.random.default_rng(2)
    yields = _yields(5.0 + rng.normal(0.0, 0.2, len(MONTHS)).cumsum() * 0.3)
    yields["one_year"] = yields["five_year"] + rng.normal(size=len(MONTHS))
    _, bills = _shares_and_bills()
    before = shares(yields, bills)
    changed = yields.copy()
    changed.loc["2010-05":] += 3.0
    after = shares(changed, bills)
    pd.testing.assert_frame_equal(before.loc[:"2010-04"], after.loc[:"2010-04"])
    assert set(before["bonds_when_paid"]) == {0.0, 1.0}
    assert before["bonds_in_trend"].isna().sum() == 12


def test_steady_pay_above_costs_is_supported() -> None:
    noise = np.random.default_rng(6).normal(0.0, 0.05, len(MONTHS))
    market, bills = _shares_and_bills()
    found = look(market, bills, _yields(6.0 + noise)).ideas
    assert set(found) == set(REASONS)
    assert found["bonds_on_top"].supported
    assert found["bonds_on_top"].yearly_vs_market == pytest.approx(0.035, abs=0.004)
    assert found["bonds_on_top"].sharpe > found["bonds_on_top"].market_sharpe


def test_pay_below_the_cost_of_borrowing_is_not() -> None:
    market, bills = _shares_and_bills(0.038)
    noise = np.random.default_rng(6).normal(0.0, 0.05, len(MONTHS))
    result = look(market, bills, _yields(4.0 + noise)).ideas["bonds_on_top"]
    assert result.yearly_vs_market < 0.0
    assert not result.supported


def test_a_gain_in_one_half_only_is_not_support() -> None:
    market, bills = _shares_and_bills()
    level = np.where(MONTHS.astype(str) < "1994-08", 14.0, 1.0)
    noise = np.random.default_rng(6).normal(0.0, 0.02, len(MONTHS))
    result = look(market, bills, _yields(level + noise)).ideas["bonds_on_top"]
    assert result.middle == "1994-08"
    assert result.first_half_vs_market > 0.0 > result.second_half_vs_market
    assert result.adjusted_p < 0.05
    assert not result.supported


def test_missing_months_are_refused() -> None:
    market, bills = _shares_and_bills()
    with pytest.raises(ValueError, match="cover"):
        look(market, bills, _yields().iloc[:-1])
    with pytest.raises(ValueError, match="no choice"):
        look(market, bills, _yields().assign(four_year=np.nan))


def test_the_saved_yields_cover_every_month() -> None:
    path = Path(__file__).parents[3] / "docs/evidence/ADR-535/yields.csv"
    saved = pd.read_csv(path, index_col="month")
    assert list(saved.index) == [str(month) for month in MONTHS]
    assert saved.notna().all().all()
    assert saved.to_numpy().max() < 20.0
