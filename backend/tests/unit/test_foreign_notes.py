"""The passing rule on other countries' notes: same choices, same costs, one look (ADR-537)."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.bonds_on_top import note_returns, shares
from app.research.lab.foreign_notes import COUNTRIES, START, country_gaps, look

MONTHS = pd.period_range("1972-12", "2026-11", freq="M")


def _trending(seed: int, strength: float) -> pd.DataFrame:
    """Yields whose monthly changes last (`strength` near 1) or are pure noise (0)."""
    rng = np.random.default_rng(seed)
    change, changes = 0.0, []
    for shock in rng.normal(0.0, 0.2, len(MONTHS)):
        change = strength * change + (1.0 - strength**2) ** 0.5 * shock
        changes.append(change)
    walk = np.cumsum(changes)
    five = pd.Series(6.0 + walk - np.linspace(walk[0], walk[-1], len(walk)), index=MONTHS)
    return pd.DataFrame({"one_year": five, "four_year": five, "five_year": five})


def _world(strength: float) -> dict[str, pd.DataFrame]:
    tables = {name: _trending(seed, strength) for seed, name in enumerate(COUNTRIES)}
    tables["Canada"] = tables["Canada"].loc["1986-01":]
    return tables


def _market() -> tuple[pd.Series, pd.Series]:
    noise = np.random.default_rng(9).normal(0.0, 0.04, len(MONTHS))
    return pd.Series(noise - noise.mean() + 0.008, index=MONTHS), pd.Series(0.003, index=MONTHS)


def test_the_choices_are_those_of_the_first_test() -> None:
    table = _trending(3, 0.9)
    bills = (table["one_year"].shift(1) - 0.5) / 1200.0
    first = shares(table, bills)["bonds_in_trend"].shift(1).dropna()
    pd.testing.assert_series_equal(country_gaps(table)["held"], first, check_names=False)


def test_costs_are_the_one_year_yield_and_a_charge_for_each_change() -> None:
    table = _trending(3, 0.9)
    gaps = country_gaps(table)
    paid = note_returns(table) - table["one_year"].shift(1) / 1200.0
    assert np.allclose(gaps["always"], paid.loc[gaps.index])
    kept = (gaps["held"] == 1.0) & (gaps["held"].shift(1) == 1.0)
    bought = (gaps["held"] == 1.0) & (gaps["held"].shift(1) == 0.0)
    assert np.allclose(gaps["trend"][kept], gaps["always"][kept])
    assert np.allclose(gaps["trend"][bought], gaps["always"][bought] - 0.001)


def test_later_yields_do_not_change_earlier_months() -> None:
    table = _trending(3, 0.9)
    changed = table.copy()
    changed.loc["2010-05":] += 2.0
    pd.testing.assert_frame_equal(
        country_gaps(table).loc[:"2010-04"], country_gaps(changed).loc[:"2010-04"]
    )


def test_lasting_trends_are_supported() -> None:
    result = look(*_market(), _world(0.9))
    assert result.supported
    assert result.yearly_from_timing > 0.0
    assert result.countries["Canada"].start == "1987-02"
    assert result.start == str(START)


def test_yields_without_trends_are_not() -> None:
    assert not look(*_market(), _world(0.0)).supported


def test_a_gain_in_two_countries_is_not_enough() -> None:
    tables = _world(0.95)
    for name in ("Japan", "Canada"):
        tables[name] = tables[name] * 0.0 + 4.0
        tables[name]["one_year"] = 9.0
    result = look(*_market(), tables)
    assert result.countries["Japan"].yearly_gain <= 0.0
    assert max(result.p_vs_market, result.p_sharpe) <= 0.05
    assert not result.supported


def test_gaps_and_other_countries_are_refused() -> None:
    tables = _world(0.5)
    with pytest.raises(ValueError, match="missing"):
        country_gaps(tables["UK"].drop(pd.Period("1990-01", "M")))
    with pytest.raises(ValueError, match="too early"):
        look(*_market(), {**tables, "UK": tables["UK"].loc[:"2026-09"]})
    with pytest.raises(ValueError, match="differ"):
        look(*_market(), {"UK": tables["UK"]})
    late = {name: table.loc["1980-01":] for name, table in tables.items()}
    with pytest.raises(ValueError, match="start"):
        look(*_market(), late)
