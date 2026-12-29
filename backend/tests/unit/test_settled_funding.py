"""Funding checks on invented trades, prices and credits."""

from dataclasses import replace
from datetime import date
from decimal import Decimal as D

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.benchmarks.dividends import CashDividend, dividend_ledger
from app.research.benchmarks.funding import audit_funding

DAYS = tuple(date(2024, 6, d) for d in (3, 4, 5, 6, 7, 10, 11))
BUY, DELIVERY, SALE, CASH, CREDIT, REBUY, END = DAYS
EVENT = CashDividend("e", "A", "ordinary_usd", SALE, SALE, CREDIT, CREDIT, D(1))
PRICES = {d: D(10 if d < SALE else 9) for d in DAYS}


def test_funding_credit_at_close_cannot_fund_same_close_purchase() -> None:
    for day in (CREDIT, REBUY):
        units = {d: D(100 if d < SALE or d >= day else 0) for d in DAYS}
        settlements = {BUY: DELIVERY, SALE: CASH, day: END}
        if day == CREDIT:
            with pytest.raises(ValueError, match="insufficient cash"):
                audit_funding("A", DAYS, PRICES, units, settlements, [EVENT], D(1001), D(".001"))
        else:
            marks = audit_funding(
                "A", DAYS, PRICES, units, settlements, [EVENT], D(1001), D(".001")
            )
            assert marks[2].equity == D("999.10")
            assert marks[3].cash == D("899.10")
            assert marks[5].cash == D("98.20")
            assert marks[5].equity == D("998.20")


def test_funding_overlapping_settlements_and_unpaid_dividend() -> None:
    units = dict(zip(DAYS, map(D, [40, 60, 60, 50, 0, 0, 0]), strict=True))
    settlements = {BUY: SALE, DELIVERY: SALE, CASH: END, CREDIT: END}
    unpaid = replace(EVENT, credited=None)
    marks = audit_funding("A", DAYS, PRICES, units, settlements, [unpaid], D(700), D(0))
    assert tuple(m.dividend for m in marks) == dividend_ledger("A", DAYS, units, [unpaid])
    assert marks[2].settled_units == 60
    assert marks[4].sale_claim == 540
    assert marks[-1].sale_claim == 0
    assert marks[-1].cash == 640
    assert marks[-1].dividend.overdue == 60
    assert all(m.equity == 700 for m in marks)


@pytest.mark.parametrize("delivery", [None, SALE, END])
def test_funding_unsettled_inventory_cannot_be_sold(delivery: date | None) -> None:
    units = {d: D(d < SALE) for d in DAYS}
    with pytest.raises(ValueError, match="settled units"):
        audit_funding("A", DAYS, PRICES, units, {BUY: delivery, SALE: CASH}, [], D(10), D(0))


def test_funding_unsettled_sale_remains_a_claim_at_horizon() -> None:
    units = {d: D(d < SALE) for d in DAYS}
    for when in (None, date(2024, 6, 12)):
        marks = audit_funding(
            "A", DAYS, PRICES, units, {BUY: DELIVERY, SALE: when}, [], D(10), D(0)
        )
        assert marks[-1].cash == 0
        assert marks[-1].sale_claim == marks[-1].equity == 9


def test_funding_bad_trade_inputs_fail() -> None:
    units = dict.fromkeys(DAYS, D(1))
    for settlements in ({}, {BUY: BUY}, {BUY: date(2024, 6, 8)}, {BUY: END, SALE: END}):
        with pytest.raises(ValueError, match="settlement"):
            audit_funding("A", DAYS, PRICES, units, settlements, [], D(10), D(0))
    for prices, cash, rate in (
        ({}, D(10), D(0)),
        ({**PRICES, BUY: D(0)}, D(10), D(0)),
        (PRICES, D("NaN"), D(0)),
        (PRICES, D(10), D(1)),
    ):
        with pytest.raises(ValueError):
            audit_funding("A", DAYS, prices, units, {BUY: END}, [], cash, rate)


@given(
    size=st.integers(1, 100),
    bps=st.integers(0, 100),
    closes=st.lists(st.integers(1, 200), min_size=len(DAYS), max_size=len(DAYS)),
)
def test_funding_equity_changes_only_with_price_income_and_cost(
    size: int, bps: int, closes: list[int]
) -> None:
    prices = dict(zip(DAYS, map(D, closes), strict=True))
    units = {d: D(size if d < SALE or d >= REBUY else 0) for d in DAYS}
    settlements = {BUY: DELIVERY, SALE: CASH, REBUY: None}
    rate = D(bps) / 10000
    initial = D(50000)
    marks = audit_funding("A", DAYS, prices, units, settlements, [EVENT], initial, rate)
    equity = initial
    prev_price = prev_units = D(0)
    for day, mark in zip(DAYS, marks, strict=True):
        equity += prev_units * (prices[day] - prev_price)
        equity += D(size if day == SALE else 0)
        equity -= abs(units[day] - prev_units) * prices[day] * rate
        assert mark.equity == equity
        assert mark.cash >= 0
        prev_units, prev_price = units[day], prices[day]


def test_funding_exact_sale_proceeds_available_only_after_settlement_close() -> None:
    def repurchase(day: date) -> D:
        units = {d: D(100 if d < SALE or d >= day else 0) for d in DAYS}
        settlements = {BUY: DELIVERY, SALE: CASH, day: END}
        return audit_funding("A", DAYS, PRICES, units, settlements, [], D(1000), D(0))[-1].cash

    with pytest.raises(ValueError, match="insufficient cash"):
        repurchase(CASH)
    assert repurchase(CREDIT) == 0
