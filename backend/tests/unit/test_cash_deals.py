"""Cash parked in companies being bought for cash (ADR-580), on made-up deals."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.research.lab.cash_deals import (
    COST,
    PAYMENT_COST,
    SLOTS,
    account,
    beyond_shares,
    chosen,
    held_returns,
    look,
)

SPAN = pd.period_range("2020-01", "2020-12", freq="M")
NO_BILLS = pd.Series(0.0, index=SPAN)


def _deal(**changes: object) -> pd.DataFrame:
    row: dict[str, object] = {
        "deal": "a",
        "offer": 10.0,
        "buy_day": pd.Timestamp("2020-02-10"),
        "buy_price": 9.8,
        "end_day": pd.Timestamp("2020-04-15"),
        "end_price": 10.0,
        "paid": True,
    }
    return pd.DataFrame([row | changes])


def _prices(*rows: tuple[str, float], deal: str = "a") -> pd.DataFrame:
    table = [(deal, pd.Timestamp(day), close) for day, close in rows]
    return pd.DataFrame(table, columns=["deal", "day", "close"])


def test_marks_each_month_at_its_last_close_and_ends_at_the_payment() -> None:
    prices = _prices(("2020-02-05", 5.0), ("2020-02-25", 9.9), ("2020-02-27", 9.85))
    found = held_returns(_deal(), prices, NO_BILLS)["a"]
    assert found.loc["2020-02"] == pytest.approx(9.85 / 9.8 - 1.0 - COST)
    assert found.loc["2020-03"] == 0.0
    assert found.loc["2020-04"] == pytest.approx(10.0 * (1.0 - PAYMENT_COST) / 9.85 - 1.0)
    assert found.notna().sum() == 3


def test_a_failed_deal_is_sold_at_the_higher_cost() -> None:
    found = held_returns(_deal(paid=False, end_price=6.0), _prices(), NO_BILLS)["a"]
    assert found.loc["2020-04"] == pytest.approx(6.0 * (1.0 - COST) / 9.8 - 1.0)


def test_idle_days_of_a_month_earn_bills() -> None:
    bills = pd.Series(0.01, index=SPAN)
    found = held_returns(_deal(buy_price=10.0), _prices(), bills)["a"]
    assert found.loc["2020-02"] == pytest.approx(-COST + 0.01 * 10 / 29)
    assert found.loc["2020-03"] == pytest.approx(0.0)
    assert found.loc["2020-04"] == pytest.approx(-PAYMENT_COST + 0.01 * 15 / 30)


def test_buys_only_spreads_between_one_and_twenty_percent() -> None:
    rows = [_deal(deal=str(price), buy_price=price) for price in (8.0, 8.4, 9.8, 9.95, 10.1)]
    assert chosen(pd.concat(rows))["deal"].tolist() == ["8.4", "9.8"]


@settings(max_examples=25, deadline=None)
@given(st.integers(0, 10_000))
def test_never_holds_more_than_the_slots(seed: int) -> None:
    rng = np.random.default_rng(seed)
    buys = pd.Timestamp("2020-01-01") + pd.to_timedelta(rng.integers(0, 60, 150), "D")
    ends = buys + pd.to_timedelta(rng.integers(5, 200, 150), "D")
    rows = [
        _deal(deal=str(i), buy_day=buy, end_day=end)
        for i, (buy, end) in enumerate(zip(buys, ends, strict=True))
    ]
    kept = chosen(pd.concat(rows))
    for day in kept["buy_day"]:
        assert ((kept["buy_day"] <= day) & (kept["end_day"] >= day)).sum() <= SLOTS


def test_few_deals_leave_the_rest_in_bills() -> None:
    held = pd.DataFrame({"a": [0.10, np.nan], "b": [0.10, np.nan]}, index=SPAN[:2])
    found = account(held, pd.Series(0.01, index=SPAN[:2]))
    assert found.tolist() == pytest.approx([0.1 * 0.10 + 0.9 * 0.01, 0.01])


def test_swings_shared_with_us_shares_are_taken_out() -> None:
    shares = pd.Series(np.random.default_rng(1).normal(0.5, 4.0, 60))
    assert beyond_shares(0.2 * shares + 0.3, shares).tolist() == pytest.approx([0.3] * 60)


def test_the_look_counts_deals_and_the_futures_cost() -> None:
    shares = pd.Series(np.linspace(-0.03, 0.04, 12), index=SPAN)
    deals = pd.concat([_deal(), _deal(deal="b", buy_price=5.0)])
    result = look(deals, _prices(), NO_BILLS, shares, "2020-01", "2020-12").ideas["cash_deals"]
    assert (result.deals, result.paid) == (1, 1)
    assert result.average_gain == pytest.approx(10.0 / 9.8 - 1.0)
    gain = 10.0 * (1.0 - PAYMENT_COST) / 9.8 - 1.0 - COST
    assert result.points_a_year == pytest.approx(5.0 * gain - 0.3)
    assert not result.lead


def test_the_registered_tables_load_and_the_run_happens_once(tmp_path: Path) -> None:
    from scripts.cash_deals import load_tables, main

    deals, prices = load_tables()
    assert deals["deal"].is_unique
    assert (deals["end_day"] >= deals["buy_day"]).all()
    assert (deals["buy_day"] > deals["filed"]).all()
    assert prices["day"].max() <= pd.Timestamp("2026-06-30")
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="once"):
        main(["run", "missing.zip", str(tmp_path)])
