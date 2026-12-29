"""Notes in the last five trading days of each month (ADR-543), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.month_end_notes import LAST_DAYS, START, look

DAYS = pd.bdate_range("2018-11-01", "2026-10-30")
MONTHS = pd.period_range(START, END, freq="M")
BILLS = pd.Series(0.002, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(1).normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _left() -> np.ndarray:
    """How many trading days, this one included, each day's month still has."""
    month = DAYS.to_period("M")
    return np.array(
        [int(((month == m) & (day <= DAYS)).sum()) for day, m in zip(DAYS, month, strict=True)]
    )


def _level(late: float, early: float, spread: float = 1e-5) -> pd.Series:
    noise = np.random.default_rng(2).normal(0.0, spread, len(DAYS))
    returns = np.where(_left() <= LAST_DAYS, late, early) + noise
    return pd.Series(100.0 * np.cumprod(1.0 + returns), index=DAYS)


def test_only_the_last_five_days_count() -> None:
    result = look(MARKET, BILLS, _level(late=0.001, early=-0.002))
    found = result.look.ideas["month_end_notes"]
    # Five days of 0.1 %, less a part of a month's bills and borrowing, less two trades of 0.02 %.
    held_part = found.average_held
    assert 0.15 < held_part < 0.25
    expected = 12 * (0.005 - 0.0004) - held_part * (12 * 0.002 + 0.005)
    assert found.yearly_vs_market == pytest.approx(expected, abs=3e-4)
    assert found.supported


def test_a_gain_on_the_other_days_does_not_help() -> None:
    result = look(MARKET, BILLS, _level(late=0.0, early=0.001))
    assert result.look.ideas["month_end_notes"].yearly_vs_market < 0.0
    assert result.yearly_other_days > 0.1
    assert not result.look.ideas["month_end_notes"].supported


def test_dearer_trades_are_reported() -> None:
    result = look(MARKET, BILLS, _level(late=0.001, early=0.0))
    found = result.look.ideas["month_end_notes"]
    cheaper = found.yearly_vs_market - result.yearly_at_dear_trades
    assert cheaper == pytest.approx(24 * (0.001 - 0.0002))


def test_the_span_is_the_years_after_the_paper() -> None:
    result = look(MARKET, BILLS, _level(late=0.001, early=0.0)).look
    assert (result.start, result.end) == ("2019-01", "2026-10")


def test_missing_months_or_days_are_refused() -> None:
    level = _level(late=0.001, early=0.0)
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, level.drop(level.loc["2022-03"].index))
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, level.drop(level.loc["2022-03"].index[:9]))
    with pytest.raises(ValueError, match="cover"):
        look(MARKET.iloc[1:], BILLS, level)
