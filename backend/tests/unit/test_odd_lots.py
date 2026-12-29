"""Fewer than 100 shares sold into a company's own offer (ADR-574), on made-up offers."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts.odd_lots import load_offers, main

from app.research.lab.odd_lots import COST, SHARES, bought, clustered_p, gains, look

DAYS = pd.bdate_range("2010-01-01", "2020-12-31")
FLAT = pd.Series(0.0, index=DAYS)


def _offer(**changes: object) -> dict[str, object]:
    row: dict[str, object] = {
        "filed": pd.Timestamp("2012-03-01"),
        "low": 9.0,
        "high": 11.0,
        "stated": 9.5,
        "ended": pd.Timestamp("2012-04-02"),
        "paid": 11.0,
        "entry_day": pd.Timestamp("2012-03-02"),
        "entry": 10.0,
        "sale_day": pd.NaT,
        "sale": np.nan,
    }
    return row | changes


def _offers(rows: list[dict[str, object]]) -> pd.DataFrame:
    return pd.DataFrame(rows)


def test_buys_up_to_the_middle_of_a_range_and_only_below_a_single_price() -> None:
    rows = [
        _offer(entry=10.0),
        _offer(entry=10.01),
        _offer(low=11.0, entry=10.99),
        _offer(low=11.0, entry=11.0),
    ]
    assert list(bought(_offers(rows))) == [True, False, True, False]


def test_leaves_out_offers_without_a_close_or_with_a_wrong_match() -> None:
    rows = [_offer(entry=np.nan), _offer(entry=3.7), _offer(stated=4.9), _offer()]
    assert list(bought(_offers(rows))) == [False, False, False, True]


def test_the_gain_is_the_price_paid_less_costs_and_the_market() -> None:
    market = FLAT.copy()
    market.loc["2012-03-02"] = 0.5  # the day of the purchase does not count
    market.loc["2012-03-05"] = 0.02
    market.loc["2012-04-02"] = 0.01
    market.loc["2012-04-03"] = 0.5
    found = gains(_offers([_offer()]), market)
    assert found["gain"].iloc[0] == pytest.approx(0.10 - COST - (1.02 * 1.01 - 1.0))
    assert found["dollars"].iloc[0] == pytest.approx(found["gain"].iloc[0] * SHARES * 10.0)


def test_a_withdrawn_offer_is_sold_in_the_market_or_at_the_stated_price() -> None:
    sold = _offer(paid=np.nan, sale=8.0, sale_day=pd.Timestamp("2012-04-04"))
    unsold = _offer(paid=np.nan)
    found = gains(_offers([sold, unsold]), FLAT)["gain"]
    assert list(found) == pytest.approx([-0.2 - COST, -0.05 - COST])


def test_offers_of_one_month_count_as_one_when_they_move_together() -> None:
    months = pd.Series(np.repeat(np.arange(12), 10))
    values = pd.Series(np.repeat(np.random.default_rng(1).normal(0.01, 0.03, 12), 10))
    alone = clustered_p(values, pd.Series(np.arange(120)))
    assert clustered_p(values, months) > 3.0 * alone


@given(st.floats(min_value=1.5, max_value=40.0))
def test_gains_do_not_depend_on_the_size_of_the_price(scale: float) -> None:
    prices = ["low", "high", "stated", "paid", "entry"]
    plain = _offers([_offer(), _offer(paid=9.2)])
    scaled = plain.copy()
    scaled[prices] = plain[prices] * scale
    assert list(gains(scaled, FLAT)["gain"]) == pytest.approx(list(gains(plain, FLAT)["gain"]))


def _many(paid: float) -> pd.DataFrame:
    noise = np.random.default_rng(5).normal(0.0, 0.2, 100)
    rows = []
    for number, move in enumerate(noise):
        filed = pd.Timestamp("2011-01-03") + pd.DateOffset(months=number)
        days = [filed + pd.offsets.BDay(n) for n in (0, 1, 22)]
        rows.append(_offer(filed=days[0], entry_day=days[1], ended=days[2], paid=paid + move))
    return _offers(rows)


def test_a_real_gain_is_supported_and_none_is_not() -> None:
    good = look(_many(10.4), FLAT).ideas["odd_lots"]
    assert good.supported
    assert good.lead_p
    assert good.points_a_year < 0.5  # 40 dollars an offer is too little for a lead
    assert not good.lead
    assert good.dollars_a_year_after_fees < good.dollars_a_year
    assert not look(_many(10.0), FLAT).ideas["odd_lots"].supported


def test_a_gain_only_in_the_first_half_is_not_supported() -> None:
    offers = _many(11.5)
    offers.loc[50:, "paid"] = 9.9
    result = look(offers, FLAT).ideas["odd_lots"]
    assert result.p_vs_market < 0.05
    assert not result.supported


def test_the_frozen_table_keeps_its_own_order_of_days() -> None:
    offers = load_offers()
    closes = offers["entry"].notna()
    assert len(offers) == 384
    assert int(closes.sum()) == 239
    assert (offers["entry_day"] > offers["filed"])[closes].all()
    assert (offers["ended"] > offers["entry_day"])[closes].all()
    assert (offers["low"] <= offers["high"]).all()
    assert offers["ended"].max() <= pd.Timestamp("2026-06-30")
    assert int(offers["paid"].isna().sum()) == 5


def test_the_look_runs_only_once(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        main(["run", "absent.zip", str(tmp_path)])
