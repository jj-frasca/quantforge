"""Currencies on top of shares: returns, choices known in time, and one look (ADR-538)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from app.research.lab.currencies_on_top import REASONS, currency_returns, look, positions

MONTHS = pd.period_range("1972-12", "2026-11", freq="M")
NAMES = ["UK", "Germany", "Japan", "Canada"]


def _world(seed: int = 1) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(seed)
    moves = rng.normal(0.0, 0.025, (len(MONTHS), 4))
    dollars = pd.DataFrame(np.exp((moves - moves.mean(axis=0)).cumsum(axis=0)), MONTHS, NAMES)
    yields = pd.DataFrame(5.0 + rng.normal(0.0, 1.0, (len(MONTHS), 4)), MONTHS, NAMES)
    yields.loc[:"1980-07", "Japan"] = np.nan
    return dollars, yields, pd.Series(5.0, index=MONTHS)


def _market() -> tuple[pd.Series, pd.Series]:
    noise = np.random.default_rng(9).normal(0.0, 0.04, len(MONTHS))
    return pd.Series(noise - noise.mean() + 0.008, index=MONTHS), pd.Series(0.003, index=MONTHS)


def test_a_steady_currency_earns_the_gap_between_rates() -> None:
    _, yields, us = _world()
    yields[:] = 8.0
    flat = pd.DataFrame(1.5, MONTHS, NAMES)
    returns = currency_returns(flat, yields, us).iloc[1:]
    assert np.allclose(returns, np.exp(0.08 / 12.0) - np.exp(0.05 / 12.0))


def test_a_rising_currency_adds_its_rise() -> None:
    _, yields, us = _world()
    yields[:] = 5.0
    dollars = pd.DataFrame(1.0, MONTHS, NAMES)
    dollars.loc["2000-01":, "UK"] = 1.1
    returns = currency_returns(dollars, yields, us)
    assert returns.loc["2000-01", "UK"] == pytest.approx(0.1 * np.exp(0.05 / 12.0))
    assert returns.loc["2000-01", "Japan"] == pytest.approx(0.0)


def test_sides_follow_the_rules() -> None:
    dollars, yields, us = _world()
    side = positions(dollars, yields, us)
    month = pd.Period("1999-05", "M")
    assert set(side) == set(REASONS)
    assert (side["currency_carry"].loc[month] == np.sign(yields.loc[month] - 5.0)).all()
    assert (side["dollar_carry"].loc[month] == np.sign(yields.loc[month].mean() - 5.0)).all()
    assert side["currency_carry"].loc[:"1980-07", "Japan"].isna().all()
    assert side["currency_trend"]["Japan"].first_valid_index() == pd.Period("1981-08", "M")


def test_later_data_does_not_change_earlier_choices() -> None:
    dollars, yields, us = _world()
    before = positions(dollars, yields, us)
    dollars.loc["2010-05":] *= 2.0
    yields.loc["2010-05":] += 3.0
    after = positions(dollars, yields, us)
    for idea in REASONS:
        pd.testing.assert_frame_equal(before[idea].loc[:"2010-04"], after[idea].loc[:"2010-04"])


def test_paid_carry_is_supported_and_noise_is_not() -> None:
    dollars, yields, us = _world()
    assert not any(r.supported for r in look(*_market(), dollars, yields, us).ideas.values())
    pays = np.sign(yields - 5.0).shift(1).fillna(0.0) * 0.004
    result = look(*_market(), dollars * np.exp(pays.cumsum()), yields, us).ideas
    assert result["currency_carry"].supported
    assert not result["currency_trend"].supported


def test_costs_are_charged_for_rolling_and_for_each_change() -> None:
    dollars, yields, us = _world()
    yields[:] = 5.0 + 1e-9
    still = 1.0 + (dollars - 1.0) * 1e-6
    steady = look(*_market(), still, yields, us).ideas["currency_carry"]
    assert steady.changes == 0
    assert steady.yearly_vs_market == pytest.approx(-0.002, abs=1e-5)
    # Every other month all four sides turn: 200 % of the money is traded each time.
    yields.iloc[::2] = 5.0 - 1e-9
    turning = look(*_market(), still, yields, us).ideas["currency_carry"]
    assert turning.yearly_vs_market == pytest.approx(-0.002 - 12 * 0.002, abs=1e-4)


def test_bad_inputs_are_refused() -> None:
    dollars, yields, us = _world()
    with pytest.raises(ValueError, match="differ"):
        look(*_market(), dollars[["UK"]], yields, us)
    with pytest.raises(ValueError, match="too early"):
        look(*_market(), dollars.loc[:"2026-09"], yields, us)
    yields.loc["1990-01"] = np.nan
    with pytest.raises(ValueError, match="no currency"):
        look(*_market(), dollars, yields, us)


def test_the_saved_rates_are_complete() -> None:
    path = Path(__file__).parents[3] / "docs/evidence/ADR-538/rates.csv"
    saved = pd.read_csv(path).pivot(index="month", columns="country", values="dollars")
    assert list(saved.index) == [str(month) for month in MONTHS]
    assert sorted(saved) == sorted(NAMES)
    assert saved.notna().all().all()
    assert (np.log(saved).diff().abs().max() < 0.2).all()
