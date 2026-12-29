"""Weekly views of pages on economics (ADR-559), on made-up returns and views."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.calm_attention import REASONS, START, look, positions, rises

DAYS = pd.bdate_range("2015-08-10", "2026-10-30")
MONDAYS = pd.date_range("2015-07-06", "2026-10-26", freq="W-MON")
RANDOM = np.random.default_rng(5)
SHARED = RANDOM.normal(0.0, 0.1, len(MONDAYS))
VIEWS = pd.DataFrame(
    {page: np.exp(8.0 + SHARED + RANDOM.normal(0.0, 0.05, len(MONDAYS))) for page in "abcde"},
    index=MONDAYS,
)
BILLS = pd.Series(0.0001, index=DAYS)


def _market(edge: float) -> pd.Series:
    noise = pd.Series(np.random.default_rng(6).normal(0.0004, 0.008, len(DAYS)), index=DAYS)
    return noise + 2.0 * edge * (positions(DAYS, VIEWS)["calm_attention"] - 1.0)


def test_one_busy_page_does_not_decide() -> None:
    views = VIEWS.copy() * 0.0 + 100.0
    views.loc["2020-03-02", "a"] = 9000.0
    assert rises(views).eq(0.0).all()
    views.loc["2020-03-02", ["b", "c"]] = 200.0
    assert rises(views)["2020-03-02"] == pytest.approx(np.log(2.0))


def test_a_week_counts_from_the_close_of_the_next_first_trading_day() -> None:
    views = VIEWS.copy() * 0.0 + 100.0
    views.loc["2020-05-18"] = 200.0
    days = DAYS.drop(pd.Timestamp("2020-05-25"))  # Memorial Day
    part = positions(days, views)["calm_attention"]
    low = part.index[part < 1.0]
    assert list(low) == list(pd.bdate_range("2020-05-27", "2020-06-01"))


def test_an_edge_is_found_and_noise_is_not() -> None:
    result = look(_market(0.0015), BILLS, VIEWS)
    assert (result.start, result.end) == (str(START), str(END))
    assert result.ideas["calm_attention"].supported and list(result.ideas) == list(REASONS)
    assert not look(_market(0.0), BILLS, VIEWS).ideas["calm_attention"].supported


def test_missing_weeks_are_refused() -> None:
    with pytest.raises(ValueError, match="no views"):
        look(_market(0.0), BILLS, VIEWS.drop(pd.Timestamp("2018-06-04")))
    with pytest.raises(ValueError, match="months"):
        look(_market(0.0).loc[:"2026-05"], BILLS, VIEWS)
