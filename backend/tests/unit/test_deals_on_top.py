"""Merger funds on top of US shares (ADR-542), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.deals_on_top import FUNDS, REASONS, START, look

MONTHS = pd.period_range(START - 1, END, freq="M")
BILLS = pd.Series(0.002, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(1).normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _table(first: np.ndarray, second: np.ndarray) -> pd.DataFrame:
    grown = [10.0 * np.cumprod(1.0 + returns) for returns in (first, second)]
    return pd.DataFrame(dict(zip(FUNDS, grown, strict=True)), index=MONTHS)


def _noise(seed: int, mean: float, spread: float) -> np.ndarray:
    return np.random.default_rng(seed).normal(mean, spread, len(MONTHS))


def test_the_funds_count_in_equal_parts_after_bills_and_borrowing() -> None:
    table = _table(_noise(2, 0.004, 1e-5), _noise(3, 0.008, 1e-5))
    found = look(MARKET, BILLS, table).ideas["deals_on_top"]
    assert found.yearly_vs_market == pytest.approx(12 * 0.004 - 0.005, abs=2e-4)
    assert found.average_held == 1.0
    assert found.supported


def test_more_shares_in_disguise_are_not_supported() -> None:
    shares = 1.5 * (MARKET - 0.002).to_numpy() + 0.002
    found = look(MARKET, BILLS, _table(shares, shares)).ideas["deals_on_top"]
    assert found.yearly_vs_market > 0.02
    assert found.p_sharpe > 0.05
    assert not found.supported


def test_the_span_and_the_reason_are_fixed() -> None:
    result = look(MARKET, BILLS, _table(_noise(4, 0.004, 0.01), _noise(5, 0.004, 0.01)))
    assert (result.start, result.end) == ("1999-01", "2026-10")
    assert list(result.ideas) == list(REASONS)


def test_missing_months_are_refused() -> None:
    table = _table(_noise(4, 0.004, 0.01), _noise(5, 0.004, 0.01))
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, table.drop(MONTHS[9]))
    table.iloc[50, 1] = np.nan
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, table)
