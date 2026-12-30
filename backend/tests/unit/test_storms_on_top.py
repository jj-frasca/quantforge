"""A catastrophe bond fund on top of US shares (ADR-584), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.storms_on_top import FUND, HELD, REASONS, START, look

MONTHS = pd.period_range(START - 1, END, freq="M")
BILLS = pd.Series(0.002, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(1).normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _fund(returns: np.ndarray) -> pd.Series:
    return pd.Series(10.0 * np.cumprod(1.0 + returns), index=MONTHS, name=FUND)


def _noise(seed: int, mean: float, spread: float) -> np.ndarray:
    return np.random.default_rng(seed).normal(mean, spread, len(MONTHS))


def test_half_the_money_counts_after_bills_and_borrowing() -> None:
    found = look(MARKET, BILLS, _fund(_noise(2, 0.006, 1e-5))).ideas["storms_on_top"]
    assert found.yearly_vs_market == pytest.approx(HELD * (12 * 0.004 - 0.005), abs=2e-4)
    assert found.average_held == HELD == 0.5
    assert found.changes == 0
    assert found.supported


def test_more_shares_in_disguise_are_not_supported() -> None:
    shares = 1.5 * (MARKET - 0.002).to_numpy() + 0.002
    found = look(MARKET, BILLS, _fund(shares)).ideas["storms_on_top"]
    assert found.yearly_vs_market > 0.01
    assert found.p_sharpe > 0.05
    assert not found.supported


def test_a_gain_in_one_half_only_is_not_supported() -> None:
    returns = _noise(3, 0.0, 1e-4)
    returns[: len(returns) // 2 + 1] += 0.001
    returns[len(returns) // 2 + 1 :] += 0.03
    found = look(MARKET, BILLS, _fund(returns)).ideas["storms_on_top"]
    assert found.first_half_vs_market < 0.0 < found.second_half_vs_market
    assert not found.supported


def test_the_span_starts_after_the_paper() -> None:
    result = look(MARKET, BILLS, _fund(_noise(4, 0.004, 0.01)))
    assert (result.start, result.end) == ("2013-11", "2026-10")
    assert list(result.ideas) == list(REASONS)


def test_missing_months_are_refused() -> None:
    fund = _fund(_noise(4, 0.004, 0.01))
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, fund.drop(MONTHS[9]))
    fund.iloc[50] = np.nan
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, fund)
