"""The passing note rule on a real fund and the S&P 500 (ADR-539), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.real_notes import END, FIRST, START, fund_returns, look

MONTHS = pd.period_range(FIRST - 1, END, freq="M")


def _table(fund: np.ndarray, price: float = 10.0) -> pd.DataFrame:
    rng = np.random.default_rng(3)
    stocks = rng.normal(0.008, 0.04, len(MONTHS))
    return pd.DataFrame(
        {
            "index_level": 100.0 * np.cumprod(1.0 + stocks),
            "fund_level": 5.0 * np.cumprod(1.0 + fund),
            "fund_price": price,
        },
        index=MONTHS,
    )


BILLS = pd.Series(0.002, index=MONTHS)


def test_missing_payments_are_added_back() -> None:
    table = _table(np.zeros(len(MONTHS)), price=10.0)
    returns = fund_returns(table)
    assert returns.loc["1993-12"] == pytest.approx(0.0413)
    assert returns.loc["1994-12"] == pytest.approx(0.0027)
    assert returns.loc["1996-05"] == pytest.approx(0.0)


def test_a_fund_that_always_beats_bills_is_held_from_the_first_month() -> None:
    noise = np.random.default_rng(5).normal(0.0, 0.0005, len(MONTHS))
    result = look(_table(0.006 + noise), BILLS, tried=168)
    assert result.start == str(START)
    assert result.rule.average_held == 1.0
    assert result.rule.changes == 0
    assert result.rule.yearly_vs_market == pytest.approx(0.0434, abs=0.002)
    assert result.yearly_if_always == pytest.approx(result.rule.yearly_vs_market, abs=1e-4)
    assert result.real and result.lead


def test_a_fund_that_never_beats_bills_is_never_held() -> None:
    result = look(_table(np.full(len(MONTHS), 0.0)), BILLS, tried=168)
    assert result.rule.average_held < 0.1
    assert not result.real and not result.lead


def test_the_choice_does_not_see_the_month_it_is_held() -> None:
    rng = np.random.default_rng(8)
    fund = rng.normal(0.003, 0.01, len(MONTHS))
    changed = fund.copy()
    changed[-1] += 0.05
    before, after = (look(_table(f), BILLS, tried=168).rule for f in (fund, changed))
    assert before.average_held == after.average_held


def test_the_bar_counts_every_idea() -> None:
    rng = np.random.default_rng(2)
    table = _table(rng.normal(0.0045, 0.012, len(MONTHS)))
    few, many = look(table, BILLS, tried=1), look(table, BILLS, tried=168)
    assert few.bar == pytest.approx(0.05)
    assert many.bar == pytest.approx(0.05 / 168)
    assert few.rule.p_vs_market == many.rule.p_vs_market
    assert few.lead == few.real
    assert not many.lead


def test_missing_months_are_refused() -> None:
    table = _table(np.zeros(len(MONTHS)))
    with pytest.raises(ValueError, match="cover"):
        look(table.drop(MONTHS[50]), BILLS, tried=168)
    with pytest.raises(ValueError, match="cover"):
        look(table, BILLS.iloc[:-1], tried=168)
