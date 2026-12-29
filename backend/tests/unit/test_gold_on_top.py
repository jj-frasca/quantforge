"""Gold on top of US shares (ADR-545), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.gold_on_top import PART, REASONS, choices, gold_returns, look, months_tested

MONTHS = pd.period_range("1972-01", "2026-10", freq="M")
BILLS = pd.Series(0.003, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(1).normal(0.009, 0.045, len(MONTHS)), index=MONTHS)
PRICES = pd.Series(40.0 * 1.001 ** np.arange(len(MONTHS)), index=MONTHS)
# Inflation that swings around the bill yield every few years.
SWINGS = PRICES * np.exp(0.1 * np.sin(np.arange(len(MONTHS)) / 10.0))


def _gold(returns: np.ndarray) -> pd.DataFrame:
    table = pd.DataFrame({"dollars": 100.0 * np.cumprod(1.0 + returns)}, index=MONTHS)
    table["source"] = np.where(table.index <= pd.Period("1998-12", "M"), "fixing", "fund")
    return table[(table.index <= "1998-12") | (table.index >= "2004-11")]


def _steady(monthly: float, spread: float = 1e-5) -> pd.DataFrame:
    return _gold(np.random.default_rng(2).normal(monthly, spread, len(MONTHS)))


def test_the_two_sources_are_never_joined() -> None:
    returns = gold_returns(_steady(0.004))
    assert np.isnan(returns.loc["2004-11"])
    assert returns.loc["2004-12"] == pytest.approx(0.004, abs=1e-4)
    assert returns.loc["1990-05"] == pytest.approx(0.004 - 0.004 / 12, abs=1e-4)
    months = months_tested()
    assert (str(months[0]), str(months[-1])) == ("1975-01", "2026-10")
    assert "1999-01" not in months.astype(str) and "2005-11" not in months.astype(str)
    assert len(months) == 288 + 251


def test_a_quarter_of_the_money_earns_the_gain_after_bills_and_borrowing() -> None:
    found = look(MARKET, BILLS, _steady(0.013), SWINGS).ideas["gold_on_top"]
    assert found.yearly_vs_market == pytest.approx(
        PART * (12 * 0.010 - 0.005 - 0.004 * 288 / 539), abs=1e-3
    )
    assert found.average_held == PART
    assert found.supported


def test_the_trend_waits_for_a_year_that_beat_bills() -> None:
    chosen = choices(BILLS, _steady(0.001), PRICES)["gold_in_trend"]
    assert chosen.loc[months_tested()].eq(0.0).all()
    chosen = choices(BILLS, _steady(0.006), PRICES)["gold_in_trend"]
    assert chosen.loc[months_tested()].eq(PART).all()


def test_bills_lose_when_known_inflation_is_above_their_yield() -> None:
    quick = PRICES.copy()
    quick.loc["1990-01":] = quick.loc["1989-12"] * 1.02 ** np.arange(1, len(quick["1990-01":]) + 1)
    chosen = choices(BILLS, _steady(0.004), quick)["gold_when_bills_lose"]
    # Prices of January are published in February, so February's end is the first to know them.
    assert chosen.loc["1990-01"] == 0.0
    assert chosen.loc["1990-03"] == PART


def test_a_missing_price_index_uses_the_last_one_published() -> None:
    gap = PRICES.drop(pd.Period("2025-10", "M"))
    chosen = choices(BILLS, _steady(0.004), gap)["gold_when_bills_lose"]
    assert chosen.loc["2025-11"] == 0.0


def test_a_choice_never_uses_a_later_month() -> None:
    table = _steady(0.004, 0.04)
    changed = table.copy()
    changed.loc["2010-01":, "dollars"] *= 3.0
    before, after = (choices(BILLS, data, PRICES) for data in (table, changed))
    pd.testing.assert_frame_equal(before.loc[:"2009-12"], after.loc[:"2009-12"])


def test_noise_is_not_supported_and_the_reasons_are_fixed() -> None:
    result = look(MARKET, BILLS, _steady(0.003, 0.05), SWINGS)
    assert list(result.ideas) == list(REASONS)
    assert not any(found.supported for found in result.ideas.values())


def test_missing_months_are_refused() -> None:
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, _steady(0.004).drop(pd.Period("1985-05", "M")), PRICES)
