"""Fuels with low and high stocks (ADR-555), on made-up stocks and returns."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.scarce_fuels import FUELS, SIZE, START, gaps_from_usual, look

WEEKS = pd.date_range("2004-01-02", "2026-10-30", freq="W-FRI")
MONTHS = pd.period_range("2004-01", END, freq="M")
RANDOM = np.random.default_rng(3)


def _walk(size: int) -> np.ndarray:
    steps = RANDOM.normal(0.0, 0.03, size)
    level = np.zeros(size)
    for place in range(1, size):
        level[place] = 0.95 * level[place - 1] + steps[place]
    return 100.0 * np.exp(level)


STOCKS = {fuel: pd.Series(_walk(len(WEEKS)), index=WEEKS) for fuel in FUELS}
STOCKS["gas"] = STOCKS["gas"].loc["2010":]
STOCKS["gas_monthly"] = pd.Series(_walk(len(MONTHS)), index=MONTHS)
KNOWN = gaps_from_usual(STOCKS, MONTHS)
BILLS = pd.Series(0.001, index=MONTHS)
MARKET = pd.Series(RANDOM.normal(0.009, 0.04, len(MONTHS)), index=MONTHS)


def _funds(edge: float) -> pd.DataFrame:
    noise = np.random.default_rng(4).normal(0.0, 0.06, (len(MONTHS), 3))
    return -edge * np.sign(KNOWN).shift(1).fillna(0.0) + noise


def test_stocks_are_compared_with_the_same_week_of_five_years() -> None:
    flat = {fuel: pd.Series(100.0, index=WEEKS) for fuel in FUELS}
    flat["gas_monthly"] = pd.Series(100.0, index=MONTHS)
    flat["oil"].loc["2015-06-26"] = 50.0
    gap = gaps_from_usual(flat, MONTHS)["oil"]
    # Published in the week after, so it is known in July and replaced by the end of that month.
    assert gap.loc["2015-06":"2015-07"].eq(0.0).all()
    flat["oil"].loc["2015-07-24"] = 50.0
    assert gaps_from_usual(flat, MONTHS)["oil"].loc["2015-07"] == pytest.approx(np.log(0.5))


def test_gas_uses_monthly_stocks_until_the_weekly_ones_reach_back_five_years() -> None:
    changed = dict(STOCKS, gas_monthly=STOCKS["gas_monthly"] * np.linspace(1.0, 9.0, len(MONTHS)))
    moved = gaps_from_usual(changed, MONTHS)["gas"].ne(KNOWN["gas"]) & KNOWN["gas"].notna()
    assert moved.loc["2011":"2014"].all() and not moved.loc["2015-02":].any()


def test_an_edge_is_found_and_noise_is_not() -> None:
    result = look(MARKET, BILLS, STOCKS, _funds(0.02))
    assert (result.start, result.end) == (str(START), str(END))
    assert result.ideas["scarce_fuels"].supported
    assert abs(result.ideas["scarce_fuels"].average_held) <= SIZE
    assert not look(MARKET, BILLS, STOCKS, _funds(0.0)).ideas["scarce_fuels"].supported


def test_missing_data_is_refused() -> None:
    funds = _funds(0.0)
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, STOCKS, funds.drop(pd.Period("2015-05", "M")))
    with pytest.raises(ValueError, match="no figure"):
        look(MARKET, BILLS, dict(STOCKS, oil=STOCKS["oil"].loc["2009":]), funds)
