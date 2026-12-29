"""Holding the cheaper of two share classes (ADR-578), on made-up prices."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts.share_classes import main

from app.research.lab.share_classes import all_months, look, pair_months

DAYS = pd.bdate_range("2004-01-01", "2015-12-31")


def _pair(gap: np.ndarray, dollars: float = 5e6, name: str = "A B") -> pd.DataFrame:
    price = pd.Series(np.exp(gap) * 50.0, index=DAYS)
    return pd.DataFrame(
        {
            "pair": name,
            "day": DAYS,
            "close_a": price.to_numpy(),
            "close_b": 50.0,
            "total_a": price.to_numpy(),
            "total_b": 50.0,
            "dollars": dollars,
        }
    )


def _one(gap: np.ndarray, dollars: float = 5e6) -> pd.DataFrame:
    return pair_months(_pair(gap, dollars).set_index("day"))


def _step(size: float) -> np.ndarray:
    return np.where(DAYS >= "2006-03-15", size, 0.0)


def test_equal_prices_never_trade() -> None:
    found = _one(np.zeros(len(DAYS)))
    assert len(found) > 100
    assert (found[["gross", "cost"]] == 0.0).all().all()


def test_moves_into_the_cheaper_class_two_days_after_the_month() -> None:
    gap = np.where(DAYS >= "2006-04-04", 0.0, _step(0.10))
    april = _one(gap).set_index("month").loc["2006-04"]
    # Bought at the close of 4 April, the day the gap closed: no gain, only the cost.
    assert april["gross"] == pytest.approx(0.0)
    assert april["cost"] == pytest.approx(0.5 * 0.005)
    later = np.where(DAYS >= "2006-04-05", 0.0, _step(0.10))
    april = _one(later).set_index("month").loc["2006-04"]
    assert april["gross"] == pytest.approx(0.5 * (1.0 - np.exp(-0.10)))


def test_thin_classes_cost_more_or_are_left_out() -> None:
    assert _one(_step(0.10), 1e6)["cost"].max() == pytest.approx(0.5 * 0.010)
    assert _one(_step(0.10), 1e5).empty


@settings(max_examples=15, deadline=None)
@given(st.integers(min_value=0, max_value=1000))
def test_the_order_of_the_classes_does_not_matter(seed: int) -> None:
    gap = np.random.default_rng(seed).normal(0.0, 0.004, len(DAYS)).cumsum()
    days = _pair(gap).set_index("day")
    names = {
        "close_a": "close_b",
        "close_b": "close_a",
        "total_a": "total_b",
        "total_b": "total_a",
    }
    straight, turned = pair_months(days), pair_months(days.rename(columns=names))
    assert straight["gross"].to_numpy() == pytest.approx(turned["gross"].to_numpy())
    assert straight["cost"].to_numpy() == pytest.approx(turned["cost"].to_numpy())


def _prices(pull: float, count: int = 4) -> pd.DataFrame:
    made = []
    for number in range(count):
        noise = np.random.default_rng(number).normal(0.0, 0.006, len(DAYS))
        gap = np.zeros(len(DAYS))
        for day in range(1, len(DAYS)):
            gap[day] = (1.0 - pull) * gap[day - 1] + noise[day]
        made.append(_pair(gap, name=f"A{number} B{number}"))
    return pd.concat(made, ignore_index=True)


def test_gaps_that_close_are_supported_and_wandering_gaps_are_not() -> None:
    good = look(_prices(0.03)).ideas["cheaper_class"]
    assert good.supported and good.gain_a_year > 0.02 and good.pairs == 4
    assert good.gain_before_costs > good.gain_a_year
    assert good.least_without_one_pair > 0.0
    assert not look(_prices(0.0)).ideas["cheaper_class"].lead


def test_months_with_few_pairs_are_left_out() -> None:
    prices = _prices(0.03, count=3)
    short = prices[(prices["pair"] != "A2 B2") | (prices["day"] < "2012-01-01")]
    assert look(short).ideas["cheaper_class"].months == 6 * 12
    assert all_months(short)["month"].max() == pd.Period("2015-12", "M")


def test_refuses_a_second_run(tmp_path: Path) -> None:
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        main(["run", str(tmp_path / "pairs.csv"), str(tmp_path)])


def test_refuses_another_price_file(tmp_path: Path) -> None:
    (tmp_path / "pairs.csv").write_text("pair,day\n")
    with pytest.raises(SystemExit, match="not the registered file"):
        main(["check", str(tmp_path / "pairs.csv")])
