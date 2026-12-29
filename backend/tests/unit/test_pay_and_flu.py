"""Pay taxes and visits for flu (ADR-560 and ADR-561), on made-up returns."""

import numpy as np
import pandas as pd
import pytest
from scripts.pay_and_flu import load_signal

from app.research.lab.bonds_on_top import END
from app.research.lab.pay_and_flu import STARTS, growing_pay, little_flu, look, positions

DAYS = pd.bdate_range("2007-04-20", "2026-10-30")
BILLS = pd.Series(0.0001, index=DAYS)
IDEAS = sorted(STARTS)


def _market(good: pd.Series, edge: float) -> pd.Series:
    noise = pd.Series(np.random.default_rng(12).normal(0.0004, 0.008, len(DAYS)), index=DAYS)
    late = DAYS[good.index[0] < DAYS]
    return noise.add(2.0 * edge * (positions(late, good) - 1.0), fill_value=0.0)


def test_taxes_that_grow_faster_are_seen_on_the_tuesday_after() -> None:
    days = pd.bdate_range("2010-01-01", "2013-12-31")
    taxes = pd.Series(100.0, index=days)
    taxes.loc["2012-07-02":] = 150.0
    good = growing_pay(taxes)
    assert set(good.index.dayofweek) == {1}
    assert good.idxmax() == pd.Timestamp("2012-07-10")
    # The step is a year old in July 2013, so growth is falling by then.
    assert not good.loc["2013-07-16":"2013-09-24"].any()


def test_flu_is_compared_with_the_same_week_of_five_years() -> None:
    saturdays = pd.date_range("2003-01-04", "2012-12-29", freq="W-SAT")
    visits = pd.Series(2.0 + np.cos(np.arange(len(saturdays)) * 2.0 * np.pi / 52.0), saturdays)
    visits.loc["2011-11-05"] += 0.5
    good = little_flu(visits.round(6))
    assert good.index[0] == pd.Timestamp("2003-01-04") + pd.Timedelta(days=5 * 364 + 9)
    assert list(good.index[~good]) == [pd.Timestamp("2011-11-14")]


def test_a_figure_counts_from_the_day_after_its_first_close() -> None:
    good = pd.Series(
        [True, False, True], index=pd.to_datetime(["2020-05-18", "2020-05-25", "2020-06-01"])
    )
    days = pd.bdate_range("2020-05-18", "2020-06-03").drop(pd.Timestamp("2020-05-25"))
    part = positions(days, good)
    low = [day.strftime("%m-%d") for day in part.index[part < 1.0]]
    assert low == ["05-27", "05-28", "05-29", "06-01"]
    with pytest.raises(ValueError, match="recent"):
        positions(days, good.iloc[1:])


@pytest.mark.parametrize("idea", IDEAS)
def test_an_edge_is_found_and_noise_is_not(idea: str) -> None:
    good = load_signal(idea)
    result = look(idea, _market(good, 0.0012), BILLS, good)
    assert (result.start, result.end) == (str(STARTS[idea]), str(END))
    assert result.ideas[idea].supported
    assert not look(idea, _market(good, 0.0), BILLS, good).ideas[idea].supported


def test_missing_months_are_refused() -> None:
    good = load_signal("little_flu")
    with pytest.raises(ValueError, match="months"):
        look("little_flu", _market(good, 0.0).loc[:"2026-08"], BILLS, good)
    with pytest.raises(ValueError, match="recent"):
        look("little_flu", _market(good, 0.0), BILLS, good.loc[:"2020"])
