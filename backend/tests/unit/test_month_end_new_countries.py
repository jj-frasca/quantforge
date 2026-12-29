"""The month-end rule in three new countries (ADR-547), on made-up yields."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import END
from app.research.lab.month_end_new_countries import SPANS, look

MONTHS = pd.period_range("1990-01", END, freq="M")
BILLS = pd.Series(0.002, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(1).normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _tables(late: tuple[float, float, float], spread: float) -> dict[str, pd.DataFrame]:
    """The ten-year yield falls by `late` points on each of a month's last five days."""
    tables = {}
    for seed, (name, fall) in enumerate(zip(SPANS, late, strict=True)):
        first, last = (pd.Period(month, "M") for month in SPANS[name])
        days = pd.bdate_range((first - 1).start_time, last.end_time.normalize())
        month = pd.Series(days.to_period("M"), index=days)
        left = month.groupby(month).cumcount(ascending=False)
        ten = 4.0 + np.where(left < 5, -fall * (5.0 - left), 0.0)
        ten = ten + np.random.default_rng(seed).normal(0.0, spread, len(days))
        tables[name] = pd.DataFrame({"one_year": 4.0, "nine_year": ten, "ten_year": ten}, days)
    return tables


def test_countries_count_in_equal_parts_while_they_have_data() -> None:
    result = look(MARKET, BILLS, _tables((0.01, 0.01, 0.01), 1e-4))
    assert (result.look.start, result.look.end) == ("1990-04", str(END))
    found = result.look.ideas["month_end_abroad"]
    assert found.yearly_vs_market == pytest.approx(12 * (0.0005 * 9.98 - 0.0004), abs=3e-4)
    assert result.holds_up


def test_a_pattern_in_one_country_does_not_hold_up() -> None:
    result = look(MARKET, BILLS, _tables((0.05, 0.0, 0.0), 1e-3))
    assert result.look.ideas["month_end_abroad"].supported
    assert not result.holds_up


def test_noise_does_not_hold_up() -> None:
    assert not look(MARKET, BILLS, _tables((0.0, 0.0, 0.0), 0.05)).holds_up


def test_other_countries_and_short_data_are_refused() -> None:
    tables = _tables((0.0, 0.0, 0.0), 0.05)
    with pytest.raises(ValueError, match="countries"):
        look(MARKET, BILLS, {"Sweden": tables["Sweden"]})
    tables["Australia"] = tables["Australia"].loc["1995":]
    with pytest.raises(ValueError, match="Australia"):
        look(MARKET, BILLS, tables)
