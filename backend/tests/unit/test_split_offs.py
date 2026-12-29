"""Fewer than 100 shares exchanged for a subsidiary's (ADR-581), on made-up offers."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import scripts.split_offs as script
from hypothesis import given, settings
from hypothesis import strategies as st

from app.research.lab.split_offs import COST, FEE, SHARES, gains, look

DAYS = pd.bdate_range("2010-01-01", "2016-12-30")
FLAT = pd.Series(0.0, index=DAYS)


def _offers(count: int = 1, **changes: object) -> pd.DataFrame:
    rows = []
    for number in range(count):
        scheduled = pd.Timestamp("2010-03-16") + pd.DateOffset(months=3 * number)
        scheduled = pd.bdate_range(scheduled, periods=1)[0]
        rows.append(
            {"offer": f"o{number}", "ratio": 2.0, "scheduled": scheduled, "final": scheduled}
        )
    return pd.DataFrame(rows).assign(**changes)


def _prices(offers: pd.DataFrame, parent: float = 20.0, partner: float = 11.0) -> pd.DataFrame:
    rows = [
        (row.offer, side, day, close)
        for row in offers.itertuples()
        for side, close in (("parent", parent), ("partner", partner))
        for day in pd.bdate_range(row.scheduled - pd.Timedelta(days=20), periods=40)
    ]
    return pd.DataFrame(rows, columns=["offer", "side", "day", "close"])


def test_buys_six_days_before_and_sells_five_days_after() -> None:
    offers = _offers()
    found = gains(offers, _prices(offers), FLAT).iloc[0]
    assert found["buy_day"] == pd.Timestamp("2010-03-08")
    assert found["sale_day"] == pd.Timestamp("2010-03-23")
    paid = SHARES * 20.0
    got = SHARES * 2.0 * 11.0
    assert found["dollars"] == pytest.approx(got * (1 - COST) - paid * (1 + COST) - FEE)
    assert found["gain"] == pytest.approx(found["dollars"] / paid)


def test_the_return_of_us_shares_is_taken_off() -> None:
    offers = _offers()
    market = FLAT.copy()
    market.loc["2010-03-08"] = 0.5
    market.loc["2010-03-09"] = 0.02
    market.loc["2010-03-23"] = 0.01
    market.loc["2010-03-24"] = 0.5
    flat = gains(offers, _prices(offers), FLAT)["gain"].iloc[0]
    moved = gains(offers, _prices(offers), market)["gain"].iloc[0]
    assert flat - moved == pytest.approx(1.02 * 1.01 - 1.0)


def test_an_extended_offer_is_bought_on_the_first_schedule_and_sold_after_the_last() -> None:
    offers = _offers(final=pd.Timestamp("2010-03-18"))
    found = gains(offers, _prices(offers), FLAT).iloc[0]
    assert found["buy_day"] == pd.Timestamp("2010-03-08")
    assert found["sale_day"] == pd.Timestamp("2010-03-25")


def test_a_missing_sale_close_waits_and_a_missing_purchase_drops_the_offer() -> None:
    offers = _offers()
    prices = _prices(offers)
    late = prices[~((prices["side"] == "partner") & (prices["day"] == "2010-03-23"))]
    assert gains(offers, late, FLAT)["sale_day"].iloc[0] == pd.Timestamp("2010-03-24")
    gone = prices[~((prices["side"] == "parent") & (prices["day"] == "2010-03-08"))]
    assert gains(offers, gone, FLAT).empty


@settings(max_examples=25, deadline=None)
@given(st.floats(5.0, 200.0), st.floats(0.1, 20.0))
def test_an_even_exchange_loses_only_the_costs(partner: float, ratio: float) -> None:
    offers = _offers(ratio=ratio)
    found = gains(offers, _prices(offers, partner * ratio, partner), FLAT).iloc[0]
    money = SHARES * partner * ratio
    assert found["dollars"] == pytest.approx(-2.0 * COST * money - FEE)


def test_the_look_adds_up_the_years_and_the_account() -> None:
    offers = _offers(20)
    prices = _prices(offers)
    noise = np.random.default_rng(3).normal(0.0, 0.2, 20)
    shift = prices["offer"].map(dict(zip(offers["offer"], noise, strict=True)))
    prices["close"] += shift.where(prices["side"] == "partner", 0.0)
    result = look(offers, prices, FLAT).ideas["split_offs"]
    dollars = gains(offers, prices, FLAT)["dollars"].sum()
    assert (result.offers, result.taken) == (20, 20)
    assert result.points_a_year == pytest.approx(result.dollars_a_year / 1000.0)
    assert result.dollars_a_year == pytest.approx(dollars / result.years)
    assert result.supported


def test_the_registered_offers_load_and_the_run_happens_once(tmp_path: Path) -> None:
    offers = script.load_offers()
    assert (offers["final"] >= offers["scheduled"]).all()
    assert offers["ratio"].between(0.3, 30.0).all()
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="once"):
        script.main(["run", "missing.csv", "missing.zip", str(tmp_path)])
