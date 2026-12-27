"""Declared exchange dates with synthetic positions, gross dollars and credits."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.benchmarks.dividends import CashDividend, dividend_ledger


def may(day: int) -> date:
    return date(2024, 5, day)


DATES = tuple(map(may, [22, 23, 24, 28, 29, 30]))
POSITIONS = dict(zip(DATES, map(Decimal, [100, 0, 100, 0, 100, 0]), strict=True))
EVENTS = tuple(
    CashDividend(str(i), "A", "ordinary_usd", may(ex), may(record), may(30), may(30), Decimal(1))
    for i, (record, ex) in enumerate([(24, 23), (28, 24), (29, 29)])
)


def test_settlement_transition_and_sale_do_not_shift_income() -> None:
    ledger = dividend_ledger("A", DATES, POSITIONS, EVENTS)
    assert [m.earned for m in ledger] == [0, 100, 0, 0, 0, 0]
    assert [m.receivable for m in ledger] == [0, 100, 100, 100, 100, 0]
    assert [m.received for m in ledger] == [0, 0, 0, 0, 0, 100]
    wrong = sum(POSITIONS[e.record] * e.per_share for e in EVENTS)
    assert wrong - sum(m.earned for m in ledger) == 100
    cutoff = dividend_ledger("A", DATES[:-1], dict(list(POSITIONS.items())[:-1]), EVENTS)
    assert cutoff == ledger[:-1]


def test_no_cash_without_credit_and_weekend_is_recorded_at_next_close() -> None:
    monday = date(2024, 6, 3)
    sessions = (*DATES, may(31), monday)
    positions = {**POSITIONS, may(31): Decimal(0), monday: Decimal(0)}
    first = replace(EVENTS[0], credited=None)
    second = replace(first, event_id="late", credited=date(2024, 6, 1), per_share=Decimal("0.25"))
    ledger = dividend_ledger("A", sessions, positions, [first, second])
    assert ledger[-3].overdue == 0
    assert ledger[-2].overdue == ledger[-2].receivable == 125
    assert ledger[-1].received == 25
    assert ledger[-1].overdue == ledger[-1].receivable == 100


def test_refuses_unsupported_actions_claims_and_inconsistent_calendars() -> None:
    first = EVENTS[0]
    for bad in (
        replace(first, event_id=""),
        replace(first, share_class="B"),
        replace(first, kind="special"),
        replace(first, ex=may(22)),
        replace(first, ex=may(27)),
        replace(first, record=may(22)),
        replace(first, payable=may(23)),
        replace(first, credited=may(29)),
        replace(first, per_share=Decimal("NaN")),
        replace(first, per_share=Decimal("-1")),
    ):
        with pytest.raises(ValueError):
            dividend_ledger("A", DATES, POSITIONS, [bad])
    with pytest.raises(ValueError, match="event"):
        dividend_ledger("A", DATES, POSITIONS, [first, first])
    with pytest.raises(ValueError, match="opening"):
        dividend_ledger("A", DATES, POSITIONS, [], opening_claim=Decimal("1"))
    for dates in (DATES[1:], DATES[::-1], (*DATES, DATES[-1]), ()):
        with pytest.raises(ValueError, match="calendar"):
            dividend_ledger("A", dates, POSITIONS, [])
    for units in [Decimal(-1), Decimal("Infinity")]:
        with pytest.raises(ValueError, match="units"):
            dividend_ledger("A", DATES, {**POSITIONS, may(23): units}, [])


@given(st.lists(st.integers(0, 1000), min_size=6, max_size=6))
def test_every_mark_conserves_cash_and_claims(holdings: list[int]) -> None:
    positions = dict(zip(DATES, map(Decimal, holdings), strict=True))
    events = [
        replace(e, per_share=Decimal("0.1234"), credited=None if i == 1 else e.credited)
        for i, e in enumerate(EVENTS)
    ]
    gross = cash = Decimal(0)
    for mark in dividend_ledger("A", DATES, positions, events):
        gross += mark.earned
        cash += mark.received
        assert gross == cash + mark.receivable
    assert gross == Decimal("0.1234") * (holdings[0] + holdings[1] + holdings[3])
