"""ADR-526: split the units before funding the closing trade."""

from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal as D
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.benchmarks import funding as f
from app.research.benchmarks.dividends import CashDividend

DAYS = tuple(date(2024, 6, i) for i in range(3, 8))
BUY, DELIVERY, SPLIT, SALE, END = DAYS
FEE = D(".001")
CASH = D(1001)


def path() -> f.FundingPath:
    return f.FundingPath(
        "A",
        {day: D(10 if day < SPLIT else 5) for day in DAYS},
        dict(zip(DAYS, map(D, (100, 100, 200, 160, 160)), strict=True)),
        {BUY: DELIVERY, SALE: END},
        splits=(f.ForwardSplit("s", "A", SPLIT, 2),),
    )


def test_split_preserves_funding_and_claims() -> None:
    raw = path()
    constant = replace(
        raw,
        prices=dict.fromkeys(DAYS, D(10)),
        splits=(),
        positions={day: D(100 if day < SALE else 80) for day in DAYS},
    )
    assert f.minimum_opening_cash(DAYS, [raw], FEE) == CASH
    marks = f.audit_portfolio_funding(DAYS, [raw], CASH, FEE)
    baseline = f.audit_portfolio_funding(DAYS, [constant], CASH, FEE)
    for a, b in zip(marks, baseline, strict=True):
        assert (a.cash, a.fee, a.equity) == (b.cash, b.fee, b.equity)
    assert marks[2].holdings[0].settled_units == 200
    assert marks[2].fee == marks[2].holdings[0].purchase_cost == 0
    assert marks[3].holdings[0].sale_claim == marks[4].cash == D("199.80")
    assert marks[3].cash == 0
    assert marks[4].equity == D("999.80")


@given(ratio=st.integers(2, 50), after=st.integers(0, 150), price=st.integers(1, 500))
def test_trade_at_split_matches_constant_basis(ratio: int, after: int, price: int) -> None:
    before = D(price * ratio)
    fixed = f.FundingPath(
        "A",
        dict.fromkeys(DAYS, before),
        {day: D(100 if day < SPLIT else after) for day in DAYS},
        {BUY: DELIVERY, **({SPLIT: SALE} if after != 100 else {})},
    )
    raw = replace(
        fixed,
        prices={day: before if day < SPLIT else D(price) for day in DAYS},
        positions={day: D(100 if day < SPLIT else after * ratio) for day in DAYS},
        splits=(f.ForwardSplit("x", "A", SPLIT, ratio),),
    )
    budget = f.minimum_opening_cash(DAYS, [fixed], FEE)
    assert f.minimum_opening_cash(DAYS, [raw], FEE) == budget
    for a, b in zip(
        f.audit_portfolio_funding(DAYS, [raw], budget, FEE),
        f.audit_portfolio_funding(DAYS, [fixed], budget, FEE),
        strict=True,
    ):
        assert (a.equity, a.cash, a.fee) == (b.equity, b.cash, b.fee)
        assert a.holdings[0].sale_claim == b.holdings[0].sale_claim


def test_split_keeps_earlier_claims_and_uses_new_units_for_later_dividend() -> None:
    first = CashDividend("d", "A", "ordinary_usd", DELIVERY, DELIVERY, SALE, END, D(1))
    second = replace(first, event_id="e", ex=SALE, record=SALE, per_share=D(".50"))
    marks = f.audit_portfolio_funding(DAYS, [replace(path(), events=(first, second))], CASH, FEE)
    assert marks[2].holdings[0].dividend.receivable == 100
    assert marks[3].holdings[0].dividend.earned == 100
    assert marks[-1].cash == D("399.80")


def test_prior_sale_claim_does_not_split_or_fund_purchase_at_credit_close() -> None:
    p = replace(
        path(),
        prices={day: D(10 if day < SALE else 5) for day in DAYS},
        positions=dict(zip(DAYS, map(D, (100, 100, 80, 160, 160)), strict=True)),
        settlements={BUY: DELIVERY, SPLIT: END},
        splits=(f.ForwardSplit("s", "A", SALE, 2),),
    )
    marks = f.audit_portfolio_funding(DAYS, [p], CASH, FEE)
    assert marks[3].holdings[0].sale_claim == marks[4].cash == D("199.80")
    b = f.FundingPath(
        "B", dict.fromkeys(DAYS, D(5)), {day: D(int(day == END)) for day in DAYS}, {END: None}
    )
    with pytest.raises(ValueError, match="insufficient cash"):
        f.audit_portfolio_funding(DAYS, [p, b], CASH, FEE)


@pytest.mark.parametrize("due", [None, SPLIT, END])
def test_pending_purchase_cannot_cross_split(due: date | None) -> None:
    p = replace(path(), settlements={BUY: due, SALE: END})
    with pytest.raises(ValueError, match="unsettled purchase"):
        f.minimum_opening_cash(DAYS, [p], FEE)


@pytest.mark.parametrize(
    "change",
    [
        {"share_class": "B"},
        {"event_id": " "},
        {"new_per_old": 1},
        {"new_per_old": 1.5},
        {"effective": BUY},
        {"effective": datetime(2024, 6, 5, 16)},
        {"effective": date(2024, 6, 8)},
    ],
)
def test_invalid_split_refused(change: dict[str, Any]) -> None:
    # Malformed runtime values include a non-integer ratio outside the declared type.
    p = path()
    with pytest.raises(ValueError, match="split"):
        f.minimum_opening_cash(DAYS, [replace(p, splits=(replace(p.splits[0], **change),))], FEE)


def test_duplicate_identity_or_ambiguous_session_refused() -> None:
    p = path()
    s = p.splits[0]
    dividend = CashDividend("d", "A", "ordinary_usd", SPLIT, SPLIT, END, END, D(1))
    for case in (
        replace(p, splits=(s, replace(s, event_id="t"))),
        replace(p, splits=(s, replace(s, effective=END))),
        replace(p, events=(dividend,)),
        replace(p, events=(replace(dividend, event_id="s", ex=DELIVERY),)),
    ):
        with pytest.raises(ValueError, match="split"):
            f.minimum_opening_cash(DAYS, [case], FEE)


def test_unexplained_unit_change_still_requires_a_trade() -> None:
    p = replace(path(), splits=())
    with pytest.raises(ValueError, match="missing settlement"):
        f.minimum_opening_cash(DAYS, [p], FEE)
    bought = replace(p, settlements={BUY: DELIVERY, SPLIT: None, SALE: END})
    assert f.minimum_opening_cash(DAYS, [bought], FEE) == D("1501.50")


def test_sequential_splits_compound_only_in_the_affected_class() -> None:
    p = replace(
        path(),
        prices={day: D(30 if day < SPLIT else 15 if day < END else 5) for day in DAYS},
        positions={day: D(1 if day < SPLIT else 2 if day < END else 6) for day in DAYS},
        settlements={BUY: DELIVERY},
        splits=(f.ForwardSplit("t", "A", END, 3), *path().splits),
    )
    b = f.FundingPath("B", dict.fromkeys(DAYS, D(5)), dict.fromkeys(DAYS, D(2)), {BUY: DELIVERY})
    marks = f.audit_portfolio_funding(DAYS, [p, b], D("40.04"), FEE)
    assert all(mark.equity == 40 for mark in marks)
    assert [row.settled_units for row in marks[-1].holdings] == [6, 2]


def test_padded_split_replay_cannot_create_an_extra_sale() -> None:
    p = path()
    replay = replace(p.splits[0], event_id=" s ", effective=SALE)
    dividend = CashDividend(" s ", "A", "ordinary_usd", DELIVERY, DELIVERY, END, END, D(1))
    for case in (replace(p, splits=(*p.splits, replay)), replace(p, events=(dividend,))):
        with pytest.raises(ValueError, match="unpadded"):
            f.audit_portfolio_funding(DAYS, [case], CASH, FEE)


def test_intraday_labels_cannot_clear_delivery_on_the_split_date() -> None:
    days: tuple[date, ...] = (
        datetime(2024, 6, 3, 16),
        datetime(2024, 6, 4, 9),
        datetime(2024, 6, 4, 16),
        datetime(2024, 6, 6, 16),
        datetime(2024, 6, 7, 16),
    )
    p = path()
    case = replace(
        p,
        prices=dict(zip(days, p.prices.values(), strict=True)),
        positions=dict(zip(days, p.positions.values(), strict=True)),
        settlements={days[0]: days[1], days[3]: days[4]},
        splits=(replace(p.splits[0], effective=days[2]),),
    )
    with pytest.raises(ValueError, match="date-only"):
        f.minimum_opening_cash(days, [case], FEE)


def test_fractional_split_delivery_refused_before_a_residual_sale() -> None:
    qty = map(D, ("1.25", "1.25", "2.5", "2", "2"))
    p = replace(path(), positions=dict(zip(DAYS, qty, strict=True)))
    with pytest.raises(ValueError, match="fractional split"):
        f.audit_portfolio_funding(DAYS, [p], CASH, FEE)


def test_fractional_holding_can_receive_whole_split_delivery() -> None:
    qty = map(D, ("1.5", "1.5", "3", "2", "2"))
    p = replace(path(), positions=dict(zip(DAYS, qty, strict=True)))
    marks = f.audit_portfolio_funding(DAYS, [p], D("15.015"), FEE)
    assert marks[2].holdings[0].settled_units == 3
    assert marks[2].fee == 0
    assert marks[-1].cash == D("4.995")
