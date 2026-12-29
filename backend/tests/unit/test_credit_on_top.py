"""Ideas that hold credit funds on top of shares (ADR-540), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.credit_on_top import (
    FIRST,
    REASONS,
    START,
    fund_returns,
    look,
    weights,
)

MONTHS = pd.period_range(FIRST - 1, END, freq="M")
BILLS = pd.Series(0.002, index=MONTHS)


def _table(junk: np.ndarray, mortgages: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "VWEHX": 5.0 * np.cumprod(1.0 + junk),
            "VFIIX": 5.0 * np.cumprod(1.0 + mortgages),
            "VWEHX_price": 10.0,
        },
        index=MONTHS,
    )


def _market() -> pd.Series:
    return pd.Series(np.random.default_rng(4).normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _flat(value: float) -> np.ndarray:
    return np.full(len(MONTHS), value)


def test_missing_payments_are_added_back() -> None:
    returns = fund_returns(_table(_flat(0.0), _flat(0.0)))
    assert returns.loc["1986-12", "junk"] == pytest.approx(0.0118)
    assert returns.loc["2010-04", "junk"] == pytest.approx(0.00375)
    assert returns.loc["1990-01", "junk"] == pytest.approx(0.0)


def _chosen(junk: float, mortgages: float) -> dict[str, list[float]]:
    found = weights(fund_returns(_table(_flat(junk), _flat(mortgages))), BILLS)
    return {idea: table.loc["1990-01"].tolist() for idea, table in found.items()}


def test_each_idea_holds_what_the_plan_says() -> None:
    assert _chosen(0.004, 0.006) == {
        "junk_in_trend": [1.0, 0.0],
        "mortgages_on_top": [0.0, 1.0],
        "better_credit": [0.0, 1.0],
    }
    assert _chosen(0.006, 0.004)["better_credit"] == [1.0, 0.0]
    assert _chosen(0.001, 0.0) == {
        "junk_in_trend": [0.0, 0.0],
        "mortgages_on_top": [0.0, 1.0],
        "better_credit": [0.0, 0.0],
    }


def test_steady_mortgages_earn_their_rate_less_bills_and_borrowing() -> None:
    rng = np.random.default_rng(6)
    junk, noise = rng.normal(0.003, 0.02, len(MONTHS)), rng.normal(0.0, 1e-5, len(MONTHS))
    result = look(_market(), BILLS, _table(junk, 0.006 + noise))
    found = result.ideas["mortgages_on_top"]
    assert result.start == str(START)
    assert found.changes == 0
    assert found.yearly_vs_market == pytest.approx(12 * 0.004 - 0.005, abs=2e-4)
    assert found.supported


def test_junk_costs_more_to_change_than_mortgages() -> None:
    swing = np.where(np.arange(len(MONTHS)) // 24 % 2 == 0, 0.01, -0.01)
    moving, still = _table(swing, 0.3 * swing), _table(0.3 * swing, swing)
    junk = look(_market(), BILLS, moving).ideas["better_credit"]
    mortgages = look(_market(), BILLS, still).ideas["better_credit"]
    assert junk.changes == mortgages.changes
    assert junk.yearly_vs_market < mortgages.yearly_vs_market - 0.001


def test_the_choice_does_not_see_the_month_it_is_held() -> None:
    junk = np.random.default_rng(7).normal(0.004, 0.02, len(MONTHS))
    later = junk.copy()
    later[-1] = 0.5
    before, after = (
        look(_market(), BILLS, _table(j, _flat(0.003))).ideas["junk_in_trend"]
        for j in (junk, later)
    )
    assert before.average_held == after.average_held


def test_missing_months_are_refused() -> None:
    table = _table(_flat(0.003), _flat(0.003))
    with pytest.raises(ValueError, match="cover"):
        look(_market(), BILLS, table.drop(MONTHS[30]))


def test_every_idea_has_a_reason() -> None:
    result = look(_market(), BILLS, _table(_flat(0.003), _flat(0.004)))
    assert list(result.ideas) == list(REASONS)
