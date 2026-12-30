"""Buying new preferred shares before their exchange listing (ADR-585), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.before_listing import (
    COST,
    FUTURES_COST,
    PART,
    REASONS,
    kept,
    look,
)

START, END = "2010-01", "2026-10"
MONTHS = pd.period_range(START, END, freq="M")
NO_BILLS = pd.Series(0.0, index=MONTHS)


def _issues(rows: list[tuple[str, str, float, float]]) -> pd.DataFrame:
    table = pd.DataFrame(rows, columns=["bought", "sold", "paid", "received"])
    table["bought"], table["sold"] = pd.to_datetime(table["bought"]), pd.to_datetime(table["sold"])
    return table


def _monthly(gain: float, noise: float = 0.001) -> pd.DataFrame:
    drawn = np.random.default_rng(1).normal(gain, noise, len(MONTHS))
    return _issues(
        [
            (f"{month}-02", f"{month}-16", 25.0, 25.0 * (1.0 + move))
            for month, move in zip(MONTHS, drawn, strict=True)
        ]
    )


def test_a_purchase_counts_after_costs_and_bills_in_the_month_of_sale() -> None:
    bills = pd.Series(0.003, index=MONTHS)
    table = _issues([("2010-01-25", "2010-02-08", 24.5, 24.99)])
    result = look(table, bills, START, END).ideas["before_listing"]
    interest = 0.003 * 7 / 31 + 0.003 * 7 / 28
    net = 0.02 - COST - FUTURES_COST * 14 / 365 - interest
    assert result.points_a_year == pytest.approx(100 * PART * net * 12 / len(MONTHS))
    assert result.average_gain == pytest.approx(net)
    assert (result.purchases, result.months_with_a_sale) == (1, 1)


def test_at_most_four_are_held_and_the_earliest_come_first() -> None:
    rows = [(f"2012-03-0{day}", "2012-03-20", 25.0, 25.0) for day in range(1, 7)]
    rows += [("2012-03-20", "2012-04-02", 25.0, 25.0)]
    chosen = kept(_issues(rows[::-1]))
    assert list(chosen["bought"].dt.day) == [1, 2, 3, 4, 20]


def test_a_steady_gain_is_supported_and_a_loss_is_not() -> None:
    good = look(_monthly(0.015), NO_BILLS, START, END).ideas["before_listing"]
    assert good.supported and good.lead
    bad = look(_monthly(0.002), NO_BILLS, START, END).ideas["before_listing"]
    assert bad.points_a_year < 0.0
    assert not bad.supported


def test_a_gain_in_one_half_only_is_not_supported() -> None:
    table = _monthly(0.02)
    late = table["sold"] > "2018-06-01"
    table.loc[late, "received"] = 25.0
    result = look(table, NO_BILLS, START, END).ideas["before_listing"]
    assert result.first_half_points > 0.0 > result.second_half_points
    assert not result.supported


def test_a_small_gain_is_no_lead() -> None:
    result = look(_monthly(COST + 0.0015, 1e-5), NO_BILLS, START, END).ideas["before_listing"]
    assert result.supported
    assert result.points_a_year < 0.5
    assert not result.lead


def test_bad_tables_are_refused() -> None:
    with pytest.raises(ValueError, match="before"):
        look(_issues([("2012-03-05", "2012-03-05", 25.0, 25.0)]), NO_BILLS, START, END)
    with pytest.raises(ValueError, match="price"):
        look(_issues([("2012-03-05", "2012-03-15", 25.0, 0.0)]), NO_BILLS, START, END)
    with pytest.raises(ValueError, match="bills"):
        look(_monthly(0.01), NO_BILLS.iloc[5:], START, END)


def test_the_reason_is_named() -> None:
    assert list(look(_monthly(0.01), NO_BILLS, START, END).ideas) == list(REASONS)
