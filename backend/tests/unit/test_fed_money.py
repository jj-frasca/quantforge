"""The Federal Reserve's money and US shares (ADR-556), on made-up figures."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.fed_money import START, look, positions

WEEKS = pd.date_range("2008-01-02", "2026-10-28", freq="W-WED")
MONTHS = pd.period_range("2008-12", END, freq="M")
RANDOM = np.random.default_rng(1)
FED = pd.DataFrame(
    {
        "assets": 5e6 + RANDOM.normal(0.0, 5e4, len(WEEKS)).cumsum(),
        "treasury": 5e5,
        "repos": 1e5,
    },
    index=WEEKS,
)
BILLS = pd.Series(0.001, index=MONTHS)


def _market(edge: float) -> pd.Series:
    """Shares that earn `edge` more after a rise in money, and less after a fall."""
    part = positions(FED, MONTHS).shift(1).fillna(1.0) - 1.0
    return 2.0 * edge * part + np.random.default_rng(2).normal(0.01, 0.03, len(MONTHS))


def test_the_treasury_account_and_repos_take_money_away() -> None:
    flat = pd.DataFrame({"assets": 5e6, "treasury": 5e5, "repos": 1e5}, index=WEEKS)
    month = pd.period_range("2015-06", "2015-06", freq="M")
    assert positions(flat, month).iloc[0] == 0.5
    for column, step in (("assets", 1.0), ("treasury", -1.0), ("repos", -1.0)):
        moved = flat.copy()
        moved.loc["2015-06":, column] += step
        assert positions(moved, month).iloc[0] == 1.5


def test_a_figure_counts_after_it_is_published() -> None:
    late = FED.copy()
    # Wednesday 29 April 2015 comes out on 30 April and counts from 2 May.
    late.loc["2015-04-29", "assets"] = 9e9
    month = pd.period_range("2015-04", "2015-04", freq="M")
    assert positions(late, month).iloc[0] == positions(FED, month).iloc[0]


def test_an_edge_is_found_and_noise_is_not() -> None:
    result = look(_market(0.012), BILLS, FED)
    assert (result.start, result.end) == (str(START), str(END))
    assert result.ideas["money_added"].supported
    assert not look(_market(0.0), BILLS, FED).ideas["money_added"].supported


def test_missing_data_is_refused() -> None:
    with pytest.raises(ValueError, match="week"):
        positions(FED.drop(WEEKS[40]), MONTHS)
    with pytest.raises(ValueError, match="no figure"):
        look(_market(0.0), BILLS, FED.loc["2009":])
    with pytest.raises(ValueError, match="cover"):
        look(_market(0.0).iloc[:-1], BILLS, FED)
