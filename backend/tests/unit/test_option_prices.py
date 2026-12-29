"""Ideas from the prices of options (ADR-541), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.option_prices import FIRST, REASONS, START, dear, look

MONTHS = pd.period_range(FIRST, END, freq="M")
BILLS = pd.Series(0.002, index=MONTHS)


def _table(vix: np.ndarray, realised: np.ndarray, puts: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame(
        {"vix": vix, "realised": realised, "put_level": 100.0 * np.cumprod(1.0 + puts)},
        index=MONTHS,
    )


def _noise(seed: int, mean: float, spread: float) -> np.ndarray:
    return np.random.default_rng(seed).normal(mean, spread, len(MONTHS))


MARKET = pd.Series(_noise(1, 0.008, 0.04), index=MONTHS)


def test_insurance_is_dear_when_its_gap_is_above_its_own_median() -> None:
    gap = np.arange(len(MONTHS), dtype=float)
    rising = dear(_table(np.sqrt(400.0 + gap), np.full(len(MONTHS), 300.0), _noise(2, 0, 0.01)))
    assert rising.iloc[:59].isna().all()
    assert (rising.iloc[59:] == 1.0).all()
    falling = dear(_table(np.sqrt(900.0 - gap), np.full(len(MONTHS), 300.0), _noise(2, 0, 0.01)))
    assert (falling.iloc[59:] == 0.0).all()


def test_each_idea_holds_what_the_plan_says() -> None:
    vix = 20.0 + _noise(3, 0.0, 3.0)
    table = _table(vix, np.full(len(MONTHS), 250.0), _noise(4, 0.006, 0.02))
    result = look(MARKET, BILLS, table)
    known = dear(table).shift(1).loc[START:]
    assert result.start == str(START)
    assert list(result.ideas) == list(REASONS)
    assert result.ideas["dear_insurance"].average_held == pytest.approx(0.5 + known.mean())
    assert result.ideas["puts_on_top"].average_held == 1.0
    assert result.ideas["puts_when_dear"].average_held == pytest.approx(known.mean())


def test_steady_puts_earn_their_pay_less_bills_and_borrowing() -> None:
    table = _table(20.0 + _noise(5, 0, 2.0), np.full(len(MONTHS), 250.0), _noise(6, 0.006, 1e-5))
    found = look(MARKET, BILLS, table).ideas["puts_on_top"]
    assert found.yearly_vs_market == pytest.approx(12 * 0.004 - 0.005, abs=2e-4)
    assert found.supported


def test_a_signal_that_knows_the_next_month_wins_and_noise_does_not() -> None:
    ahead = MARKET.shift(-1).fillna(0.0).to_numpy()
    puts = _noise(7, 0.002, 0.02)
    flat = np.full(len(MONTHS), 100.0)
    knows = look(MARKET, BILLS, _table(np.sqrt(500.0 + 1000.0 * ahead), flat, puts))
    guess = look(MARKET, BILLS, _table(20.0 + _noise(8, 0, 2.0), flat, puts))
    assert knows.ideas["dear_insurance"].supported
    assert not guess.ideas["dear_insurance"].supported


def test_missing_months_are_refused() -> None:
    table = _table(20.0 + _noise(5, 0, 2.0), np.full(len(MONTHS), 250.0), _noise(6, 0.006, 0.01))
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, table.drop(MONTHS[70]))
    broken = table.copy()
    broken.loc[MONTHS[120], "put_level"] = np.nan
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, broken)
