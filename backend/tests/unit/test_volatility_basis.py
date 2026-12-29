"""Futures on expected swings (ADR-550), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.volatility_basis import SIZE, START, daily_gains, look, positions

DAYS = pd.bdate_range("2011-06-01", "2026-10-30")
MONTHS = pd.period_range("2011-06", END, freq="M")
BILLS = pd.Series(0.001, index=MONTHS)


def _table(decay: float, spread: float = 0.02) -> pd.DataFrame:
    """A fund that moves against shares three for one and loses `decay` a day besides."""
    drawn = np.random.default_rng(3)
    shares = drawn.normal(0.0004, 0.01, len(DAYS))
    fund = -3.0 * shares - decay + drawn.normal(0.0, spread, len(DAYS))
    return pd.DataFrame(
        {
            "fund": (1.0 + fund).cumprod(),
            "shares": (1.0 + shares).cumprod(),
            "near": 15.0,
            "far": 18.0,
        },
        index=DAYS,
    )


def _market(table: pd.DataFrame) -> pd.Series:
    daily = table["shares"].pct_change().fillna(0.0)
    return (1.0 + daily).groupby(DAYS.to_period("M")).prod() - 1.0


def test_the_fund_is_owed_when_near_swings_are_cheaper_and_held_when_dearer() -> None:
    table = _table(0.0)
    table.loc[DAYS[100], "near"] = 30.0
    held = positions(table)["fund"]
    assert held.iloc[102] == SIZE
    assert held.drop(DAYS[102]).dropna().eq(-SIZE).all()


def test_the_hedge_takes_out_the_moves_of_shares() -> None:
    table = _table(0.0, 0.001)
    held = positions(table).dropna()
    np.testing.assert_allclose(held["shares"], -3.0 * SIZE, atol=0.05)
    gains = daily_gains(table, BILLS, positions(table)).dropna()
    linked = gains.sum(axis=1).corr(table["shares"].pct_change())
    assert abs(linked) < 0.2 < abs(gains["fund"].corr(table["shares"].pct_change()))


def test_flat_prices_cost_the_charges_and_the_first_trade() -> None:
    table = _table(0.0)
    table[["fund", "shares"]] = 100.0
    held = pd.DataFrame({"fund": -0.1, "shares": -0.3}, index=DAYS)
    gains = daily_gains(table, BILLS * 0.0, held).sum(axis=1)
    charge = 0.4 * 0.005 / 252 + 0.1 * 0.03 / 252
    np.testing.assert_allclose(gains.iloc[2:], -charge)


def test_decay_is_found_and_noise_is_not() -> None:
    found = look(_market(_table(0.003)), BILLS, _table(0.003))
    assert (found.look.start, found.look.end) == (str(START), str(END))
    assert found.look.ideas["volatility_basis"].supported
    assert found.worst_day < 0.0
    noise = look(_market(_table(0.0)), BILLS, _table(0.0))
    assert not noise.look.ideas["volatility_basis"].supported


def test_a_later_price_never_changes_an_earlier_position() -> None:
    table = _table(0.001)
    changed = table.copy()
    changed.loc["2020":] *= 2.0
    changed.loc["2020":, "near"] = 90.0
    # The first day of 2020 already trades on 2019's closes.
    before, after = (positions(data).loc[:"2020-01-02"] for data in (table, changed))
    pd.testing.assert_frame_equal(before, after)


def test_bad_data_is_refused() -> None:
    table = _table(0.0)
    market = _market(table)
    with pytest.raises(ValueError, match="does not cover"):
        look(market, BILLS, table.drop(table.loc["2015-03"].index))
    with pytest.raises(ValueError, match="too late"):
        look(market, BILLS, table.loc["2011-12":])
    table.loc[DAYS[400], "far"] = np.nan
    with pytest.raises(ValueError, match="missing"):
        look(market, BILLS, table)
