"""An outsider's orders in savings banks' first share offerings (ADR-577), on made-up offerings."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts.bank_offerings import load_offerings, main

from app.research.lab.bank_offerings import MOST_A_MONTH, gains, look

DAYS = pd.bdate_range("2010-01-01", "2014-12-31")
FLAT = pd.Series(0.0, index=DAYS)


def _offering(**changes: object) -> dict[str, object]:
    row: dict[str, object] = {
        "ticker": "AAA",
        "first_day": pd.Timestamp("2012-03-01"),
        "outcome": "open",
        "most": 25_000.0,
        "price": 10.0,
        "close_day": pd.Timestamp("2012-03-02"),
        "close": 11.0,
    }
    return row | changes


def _table(*rows: dict[str, object]) -> pd.DataFrame:
    return pd.DataFrame(list(rows))


def _closed(**changes: object) -> dict[str, object]:
    return _offering(outcome="closed", price=np.nan, close_day=pd.NaT, close=np.nan) | changes


def test_the_gain_is_the_rise_less_costs_and_the_market() -> None:
    market = FLAT.copy()
    market.loc["2012-01-26"] = 0.5  # money leaves at this day's close
    market.loc["2012-01-27"] = 0.02
    market.loc["2012-03-02"] = 0.01
    market.loc["2012-03-05"] = 0.5
    found = gains(_table(_offering()), market)["dollars"].iloc[0]
    kept = 1.1 * (1.0 - 0.005) - 1.0 - 0.001
    assert found == pytest.approx(25_000.0 * (kept - (1.02 * 1.01 - 1.0)))


def test_a_closed_offering_costs_only_the_missed_market() -> None:
    market = FLAT.copy()
    market.loc["2012-03-01"] = 0.01
    market.loc["2012-03-02"] = 0.5
    found = gains(_table(_closed()), market)["dollars"].iloc[0]
    assert found == pytest.approx(25_000.0 * (-0.01 - 0.001))


def test_leaves_out_unknown_results_and_missing_closes() -> None:
    unknown = _closed(outcome="unknown")
    unpriced = _offering(close=np.nan, close_day=pd.NaT)
    assert len(gains(_table(unknown, unpriced, _offering()), FLAT)) == 1


def test_a_full_month_shares_the_limit_equally() -> None:
    found = gains(_table(*[_offering(ticker=name) for name in "ABCDEFGH"]), FLAT)
    assert found["amount"].sum() == pytest.approx(MOST_A_MONTH)
    assert found["amount"].nunique() == 1


@given(st.floats(min_value=5.0, max_value=30.0))
def test_gains_do_not_depend_on_the_size_of_the_price(price: float) -> None:
    scaled = _offering(price=price, close=1.1 * price)
    found = gains(_table(_offering(), scaled), FLAT)["dollars"]
    assert found.iloc[1] == pytest.approx(found.iloc[0])


def _many(rise: float) -> pd.DataFrame:
    noise = np.random.default_rng(4).normal(0.0, 0.05, 55)
    days = pd.bdate_range("2010-03-01", "2014-10-31", freq="BMS")
    rows = [
        _offering(first_day=day, close_day=day, close=10.0 * (1.0 + rise + move))
        for day, move in zip(days, noise, strict=False)
    ]
    return _table(*rows)


def test_steady_rises_are_supported_and_falls_are_not() -> None:
    good = look(_many(0.10), FLAT, "2010-02", "2014-11").ideas["bank_offerings"]
    assert good.supported and good.points_a_year > 10.0
    bad = look(_many(-0.05), FLAT, "2010-02", "2014-11").ideas["bank_offerings"]
    assert not bad.supported and not bad.lead


def test_months_without_an_offering_count_as_zero() -> None:
    found = look(_table(_offering()), FLAT, "2010-02", "2014-11").ideas["bank_offerings"]
    assert found.months == 58
    assert found.dollars_a_year == pytest.approx(found.average_open_gain * 25_000.0 * 12 / 58)


def test_the_registered_offerings_have_known_results() -> None:
    table = load_offerings()
    assert set(table["outcome"]) == {"open", "closed", "unknown"}
    dated = table.dropna(subset=["close"])
    assert (dated["close_day"] >= dated["first_day"]).all()
    assert set(dated["outcome"]) == {"open"}


def test_refuses_a_second_run(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        main(["run", str(tmp_path / "daily.zip"), str(tmp_path)])
