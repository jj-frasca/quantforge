"""Buying closed-end funds after their rights offers (ADR-586), on made-up prices."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.after_rights_offers import COST, PART, REASONS, look

START, END = "2006-01", "2026-11"
MONTHS = pd.period_range(START, END, freq="M")


def _offers(rows: list[tuple[str, str, float, float, float, float]]) -> pd.DataFrame:
    names = ["bought", "sold", "paid", "value_bought", "received", "value_sold"]
    table = pd.DataFrame(rows, columns=names)
    table["bought"], table["sold"] = pd.to_datetime(table["bought"]), pd.to_datetime(table["sold"])
    return table


def _monthly(gain: float, noise: float = 0.01) -> pd.DataFrame:
    drawn = np.random.default_rng(1).normal(gain, noise, len(MONTHS))
    return _offers(
        [
            (f"{month}-02", f"{month}-20", 9.0, 10.0, 9.0 * (1.0 + move), 10.0)
            for month, move in zip(MONTHS, drawn, strict=True)
        ]
    )


def test_the_gain_is_the_fund_against_its_own_assets_after_costs() -> None:
    result = look(_offers([("2012-03-05", "2012-05-30", 9.0, 10.0, 10.45, 11.0)]), START, END)
    gain = result.ideas["after_rights_offers"]
    net = (10.45 / 11.0) / (9.0 / 10.0) - 1.0 - COST
    assert gain.average_gain == pytest.approx(net)
    assert gain.points_a_year == pytest.approx(100 * PART * net * 12 / len(MONTHS))


def test_assets_that_rise_with_the_fund_are_no_gain() -> None:
    result = look(_offers([("2012-03-05", "2012-05-30", 9.0, 10.0, 18.0, 20.0)]), START, END)
    assert result.ideas["after_rights_offers"].average_gain == pytest.approx(-COST)


def test_a_steady_gain_is_supported_and_a_loss_is_not() -> None:
    good = look(_monthly(0.03), START, END).ideas["after_rights_offers"]
    assert good.supported and good.lead
    bad = look(_monthly(0.0), START, END).ideas["after_rights_offers"]
    assert bad.points_a_year < 0.0 and not bad.supported


def test_a_gain_in_one_half_only_is_not_supported() -> None:
    table = _monthly(0.03)
    table.loc[table["sold"] > "2016-06-01", "received"] = 9.0
    result = look(table, START, END).ideas["after_rights_offers"]
    assert result.first_half_points > 0.0 > result.second_half_points
    assert not result.supported


def test_the_discount_at_the_purchase_is_reported() -> None:
    result = look(_monthly(0.01), START, END).ideas["after_rights_offers"]
    assert result.middle_discount == pytest.approx(0.1)


def test_bad_tables_are_refused() -> None:
    with pytest.raises(ValueError, match="before"):
        look(_offers([("2012-03-05", "2012-03-05", 9.0, 10.0, 9.0, 10.0)]), START, END)
    with pytest.raises(ValueError, match="missing"):
        look(_offers([("2012-03-05", "2012-05-05", 9.0, 0.0, 9.0, 10.0)]), START, END)


def test_the_reason_is_named() -> None:
    assert list(look(_monthly(0.01), START, END).ideas) == list(REASONS)
