"""New shares bought from companies at a stated discount (ADR-576), on made-up plans and prices."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts.plan_discounts import load_plans, main

from app.research.lab.plan_discounts import (
    MOST_A_MONTH,
    MOST_A_PURCHASE,
    fill,
    look,
    purchases,
)

DAYS = pd.bdate_range("2010-01-01", "2013-12-31")
FLAT = pd.Series(0.0, index=DAYS)
EVERY = "1 2 3 4 5 6 7 8 9 10 11 12"


def _plan(**changes: object) -> dict[str, object]:
    row: dict[str, object] = {
        "company": "Example",
        "ticker": "AAA",
        "first_day": pd.Timestamp("2011-01-01"),
        "last_day": pd.Timestamp("2011-12-31"),
        "discount": 0.05,
        "cap": 10_000.0,
        "months": EVERY,
        "day": 15,
        "window": 1,
        "with_day": 1,
        "least": 0.0,
    }
    return row | changes


def _plans(*rows: dict[str, object]) -> pd.DataFrame:
    return pd.DataFrame(list(rows))


def _closes(ticker: str = "AAA", price: float = 20.0) -> pd.DataFrame:
    return pd.DataFrame({ticker: price}, index=DAYS)


def test_buys_on_the_next_trading_day_and_only_while_the_plan_is_in_force() -> None:
    found = purchases(_plans(_plan(first_day=pd.Timestamp("2011-01-18"))), DAYS)
    assert len(found) == 11
    assert found["bought"].iloc[0] == pd.Timestamp("2011-02-15")
    assert found["bought"].iloc[4] == pd.Timestamp("2011-06-15")
    weekend = purchases(_plans(_plan(months="1", day=15)), DAYS)
    assert list(weekend["bought"]) == [pd.Timestamp("2011-01-17")]


def test_day_31_is_the_last_trading_day_of_the_month() -> None:
    found = purchases(_plans(_plan(months="4 7", day=31)), DAYS)
    assert list(found["bought"]) == [pd.Timestamp("2011-04-29"), pd.Timestamp("2011-07-29")]


def test_limits_the_money_and_takes_the_highest_discount_first() -> None:
    rows = [_plan(ticker=name, cap=50_000.0, months="3") for name in "ABCDE"]
    rows[4]["discount"] = 0.10
    found = purchases(_plans(*rows), DAYS)
    assert found["ticker"].iloc[0] == "E"
    assert found["amount"].max() == MOST_A_PURCHASE
    assert found["amount"].sum() == MOST_A_MONTH


def test_the_gain_is_the_discount_less_costs_and_the_market() -> None:
    market = FLAT.copy()
    market.loc["2011-03-08"] = 0.5  # money leaves at this day's close
    market.loc["2011-03-09"] = 0.01
    market.loc["2011-03-22"] = 0.02  # shares are sold at this day's close
    market.loc["2011-03-23"] = 0.5
    bought = purchases(_plans(_plan(months="3")), DAYS)
    gain = fill(bought, _closes(), market)["dollars"].iloc[0]
    shares = 10_000.0 / 19.0
    costs = shares * 20.0 * 0.005 + 25.0 + 0.12 * shares + 10.0
    assert gain == pytest.approx(shares * 20.0 - costs - 10_000.0 - 10_000.0 * (1.01 * 1.02 - 1.0))


def test_uses_the_average_before_the_day_and_the_floor() -> None:
    closes = _closes()
    closes.loc["2011-03-14", "AAA"] = 10.0
    closes.loc["2011-03-15", "AAA"] = 40.0
    before = purchases(_plans(_plan(months="3", window=2, with_day=0)), DAYS)
    assert fill(before, closes, FLAT)["paid"].iloc[0] == pytest.approx(0.95 * 15.0)
    floor = purchases(_plans(_plan(months="3", window=2, with_day=1, least=0.95)), DAYS)
    assert fill(floor, closes, FLAT)["paid"].iloc[0] == pytest.approx(0.95 * 40.0)


def test_sells_at_the_first_close_and_leaves_out_what_has_none() -> None:
    closes = _closes()
    closes.loc["2011-03-22":"2011-03-25", "AAA"] = np.nan  # type: ignore[misc]
    one = purchases(_plans(_plan(months="3")), DAYS)
    assert fill(one, closes, FLAT)["sold"].iloc[0] == pd.Timestamp("2011-03-28")
    closes.loc["2011-03-22":"2011-04-08", "AAA"] = np.nan  # type: ignore[misc]
    assert fill(one, closes, FLAT)["dollars"].isna().all()
    assert fill(one, _closes("BBB"), FLAT)["dollars"].isna().all()


@given(st.floats(min_value=0.02, max_value=0.10), st.floats(min_value=5.0, max_value=80.0))
def test_a_larger_discount_never_pays_less(discount: float, price: float) -> None:
    small = purchases(_plans(_plan(months="3", discount=discount)), DAYS)
    large = purchases(_plans(_plan(months="3", discount=discount + 0.01)), DAYS)
    closes = _closes(price=price)
    first = fill(small, closes, FLAT)["dollars"].iloc[0]
    assert fill(large, closes, FLAT)["dollars"].iloc[0] > first


def test_a_steady_discount_is_supported_and_a_falling_price_is_not() -> None:
    plans = _plans(_plan(first_day=DAYS[0], last_day=DAYS[-1], cap=25_000.0))
    noise = np.random.default_rng(3).normal(0.0, 0.004, len(DAYS))
    steady = pd.DataFrame({"AAA": 20.0 * np.exp(np.cumsum(noise))}, index=DAYS)
    good = look(plans, steady, FLAT, "2010-01", "2013-11").ideas["plan_discounts"]
    assert good.supported and good.points_a_year > 5.0
    falling = pd.DataFrame({"AAA": steady["AAA"] * np.exp(-0.012 * np.arange(len(DAYS)))})
    bad = look(plans, falling, FLAT, "2010-01", "2013-11").ideas["plan_discounts"]
    assert not bad.supported and not bad.lead


def test_months_without_a_plan_count_as_zero() -> None:
    result = look(_plans(_plan()), _closes(), FLAT, "2010-01", "2013-11")
    found = result.ideas["plan_discounts"]
    assert found.months == 47
    assert found.bought == 12
    assert found.dollars_a_year == pytest.approx(found.average_dollars * 12 * 12 / 47)


def test_the_registered_plans_state_at_least_two_percent() -> None:
    plans = load_plans()
    assert plans["discount"].between(0.02, 0.10).all()
    assert (plans["first_day"] <= plans["last_day"]).all()
    assert plans["cap"].min() > 0.0


def test_refuses_other_prices_and_a_second_run(tmp_path: Path) -> None:
    wrong = tmp_path / "closes.csv"
    wrong.write_text("day,ticker,close\n")
    with pytest.raises(SystemExit, match="not the registered file"):
        main(["check", str(wrong)])
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        main(["run", str(wrong), str(wrong), str(tmp_path)])
