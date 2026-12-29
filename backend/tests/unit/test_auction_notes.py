"""Notes owed before and held after auctions (ADR-548), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.auction_notes import START, daily_gains, look, positions
from app.research.lab.bonds_on_top import END

DAYS = pd.bdate_range("2010-11-01", "2026-10-30")
MONTHS = pd.period_range("2010-11", END, freq="M")
BILLS = pd.Series(0.001, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(1).normal(0.01, 0.04, len(MONTHS)), index=MONTHS)
AUCTIONS = [DAYS[DAYS.to_period("M") == month][8] for month in MONTHS]


def _level(size: float, spread: float) -> pd.Series:
    """Prices fall by `size` on each of the five days before an auction, and rise after it."""
    drawn = np.random.default_rng(2).normal(0.0, spread, len(DAYS))
    return (1.0 + size * positions(DAYS, AUCTIONS) + drawn).cumprod()


def test_the_window_is_five_days_on_each_side() -> None:
    held = positions(DAYS, AUCTIONS[1:2])
    place = DAYS.get_loc(AUCTIONS[1])
    assert held.iloc[place - 4 : place + 1].eq(-1.0).all()
    assert held.iloc[place + 1 : place + 6].eq(1.0).all()
    assert held.abs().sum() == 10.0


def test_a_flat_price_costs_the_trades_and_the_charge() -> None:
    held = positions(DAYS, AUCTIONS)
    gains = daily_gains(pd.Series(100.0, index=DAYS), BILLS * 0.0, held)
    by_month = gains.groupby(DAYS.to_period("M")).sum().loc["2011-01":]
    # One in, two to turn, one out, and ten days of the charge.
    np.testing.assert_allclose(by_month.mean(), -4 * 0.0002 - 10 * 0.005 / 252, atol=1e-5)


def test_the_pattern_is_found_and_noise_is_not() -> None:
    found = look(MARKET, BILLS, _level(0.0005, 0.003), AUCTIONS)
    assert (found.start, found.end) == (str(START), str(END))
    assert found.ideas["notes_around_auctions"].supported
    noise = look(MARKET, BILLS, _level(0.0, 0.004), AUCTIONS).ideas["notes_around_auctions"]
    assert not noise.supported


def test_a_later_price_never_changes_an_earlier_gain() -> None:
    held = positions(DAYS, AUCTIONS)
    level = _level(0.0, 0.004)
    changed = level.copy()
    changed.loc["2020":] *= 2.0
    before, after = (daily_gains(data, BILLS, held).loc[:"2019"] for data in (level, changed))
    pd.testing.assert_series_equal(before, after)


def test_bad_dates_are_refused() -> None:
    level = _level(0.0, 0.004)
    with pytest.raises(ValueError, match="no price"):
        positions(DAYS, [pd.Timestamp("2015-07-04")])
    with pytest.raises(ValueError, match="too close"):
        positions(DAYS, [DAYS[50], DAYS[54]])
    with pytest.raises(ValueError, match="no auction"):
        look(MARKET, BILLS, level, AUCTIONS[:40] + AUCTIONS[41:])
    with pytest.raises(ValueError, match="too late"):
        look(MARKET, BILLS, level.loc["2012":], AUCTIONS)
