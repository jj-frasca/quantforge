"""Companies in their first two years after a spin-off (ADR-575), on made-up prices."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts.spin_offs import load_companies, main

from app.research.lab.spin_offs import END, FULL, MONTHS_HELD, START, holdings, look

MONTHS = pd.period_range("2006-01", "2026-10", freq="M")
BILLS = pd.Series(0.001, index=MONTHS)
MARKET = pd.Series(np.random.default_rng(2).normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _world(edge: float, late_edge: float | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A new company every month, each with `edge` a month over the market while it is young."""
    noise = np.random.default_rng(7)
    starts = pd.period_range("2006-01", "2026-05", freq="M")
    rows, levels = [], {}
    for number, bought in enumerate(starts):
        name = f"C{number}"
        rows.append({"symbol": name, "bought": bought, "price": 20.0})
        life = pd.period_range(bought, min(bought + MONTHS_HELD, END), freq="M")
        extra = pd.Series(edge, index=life)
        if late_edge is not None:
            extra[life >= pd.Period("2017-04", "M")] = late_edge
        gain = MARKET.loc[life] + extra + noise.normal(0.0, 0.08, len(life))
        gain.iloc[0] = 0.0
        levels[name] = 20.0 * (1.0 + gain).cumprod()
    return pd.DataFrame(rows), pd.DataFrame(levels).reindex(MONTHS)


def _one(**changes: object) -> pd.DataFrame:
    row = {"symbol": "A", "bought": pd.Period("2010-03", "M"), "price": 20.0}
    return pd.DataFrame([row | changes])


def _level(first: str, last: str) -> pd.DataFrame:
    return pd.DataFrame({"A": pd.Series(20.0, index=pd.period_range(first, last, freq="M"))})


def test_a_company_is_held_for_the_24_months_after_the_purchase() -> None:
    part = holdings(_one(), _level("2010-03", "2020-01"))["A"]
    held = part.index[part > 0.0]
    assert str(held[0]) == "2010-04"
    assert str(held[-1]) == "2012-03"
    assert len(held) == MONTHS_HELD


def test_a_company_that_stops_trading_is_held_to_its_last_month() -> None:
    part = holdings(_one(), _level("2010-03", "2010-09"))["A"]
    assert str(part.index[part > 0.0][-1]) == "2010-09"


def test_cheap_shares_are_left_out() -> None:
    assert holdings(_one(price=4.99), _level("2010-03", "2020-01")).to_numpy().sum() == 0.0


def test_a_lone_company_gets_a_tenth_of_the_money() -> None:
    assert holdings(_one(), _level("2010-03", "2020-01")).to_numpy().max() == 1.0 / FULL


@pytest.mark.long(22)
@settings(max_examples=15, deadline=None)
@given(st.integers(min_value=0, max_value=200))
def test_later_prices_never_change_earlier_holdings(cut: int) -> None:
    companies, levels = _world(0.0)
    month = START + cut
    known = levels.copy()
    known.loc[month + 1 :] = np.nan
    before = holdings(companies, levels).loc[:month]
    pd.testing.assert_frame_equal(holdings(companies, known).loc[:month], before)


def test_a_steady_gain_is_supported_and_none_is_not() -> None:
    good = look(*_world(0.012), MARKET, BILLS)
    assert good.look.ideas["spin_offs"].supported
    assert good.look.start == "2008-01"
    assert good.look.end == "2026-06"
    assert good.average_held == pytest.approx(24.0, abs=0.5)
    assert not look(*_world(0.0), MARKET, BILLS).look.ideas["spin_offs"].supported


def test_a_gain_that_ends_halfway_is_not_supported() -> None:
    faded = look(*_world(0.03, -0.004), MARKET, BILLS).look.ideas["spin_offs"]
    assert faded.first_half_vs_market > 0.0
    assert faded.second_half_vs_market < 0.0
    assert not faded.supported


def test_the_market_must_cover_every_month() -> None:
    with pytest.raises(ValueError, match="does not cover"):
        look(*_world(0.0), MARKET.loc["2009-01":], BILLS)


def test_the_frozen_list_of_companies() -> None:
    companies = load_companies()
    assert len(companies) == 264
    assert companies["symbol"].is_unique
    first = pd.PeriodIndex(companies["first_day"].str[:7], freq="M")
    waited = companies["bought"].astype("int64") - pd.Series(first).astype("int64")
    assert waited.between(0, 2).all()


def test_the_look_runs_only_once(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        main(["run", "absent.csv", "absent.zip", str(tmp_path)])
