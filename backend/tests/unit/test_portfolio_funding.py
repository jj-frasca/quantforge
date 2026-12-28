"""Shared settlement checks on invented positions and prices (ADR-525)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal as D

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.benchmarks import funding as f
from app.research.benchmarks.dividends import CashDividend

DAYS = tuple(date(2024, 6, i) for i in range(3, 8))
BUY, DELIVERY, SALE, CREDIT, END = DAYS
FEE = D(".001")
CASH = D(1001)
PRICES = dict.fromkeys(DAYS, D(10))


def _switch(day: date) -> list[f.FundingPath]:
    return [
        f.FundingPath(
            "A", PRICES, {d: D(50 if d < SALE else 0) for d in DAYS}, {BUY: DELIVERY, SALE: CREDIT}
        ),
        f.FundingPath("B", PRICES, dict.fromkeys(DAYS, D(50)), {BUY: DELIVERY}),
        f.FundingPath("C", PRICES, {d: D(49 if d >= day else 0) for d in DAYS}, {day: None}),
    ]


@pytest.mark.parametrize("day", [SALE, CREDIT, END])
def test_replacement_requires_one_cash_pool(day: date) -> None:
    paths = _switch(day)
    for p in paths:
        f.audit_funding(p.share_class, DAYS, p.prices, p.positions, p.settlements, [], CASH, FEE)
    need = f.minimum_opening_cash(DAYS, paths, FEE)
    assert need == (CASH if day == END else D("1491.49"))
    with pytest.raises(ValueError, match="insufficient cash"):
        f.audit_portfolio_funding(DAYS, paths, need - D(".01"), FEE)
    marks = f.audit_portfolio_funding(DAYS, paths, need, FEE)
    assert marks == f.audit_portfolio_funding(DAYS, paths[::-1], need, FEE)
    if day != END:
        with pytest.raises(ValueError, match=str(day)):
            f.audit_portfolio_funding(DAYS, paths, CASH, FEE)
    else:
        assert marks[-1].cash == D("9.01")
        assert marks[-1].equity == D("999.01")
        assert marks[-1].holdings[2].settled_units == 0


def test_dividends_and_sale_settle_together_after_trading() -> None:
    a, b, c = _switch(END)
    event = CashDividend("one", "A", "ordinary_usd", SALE, SALE, CREDIT, CREDIT, D(1))
    a = replace(a, events=(event,))
    b = replace(b, events=(replace(event, share_class="B"),))
    c = replace(c, positions={d: D(59 if d == END else 0) for d in DAYS})
    paths = [a, b, c]
    marks = f.audit_portfolio_funding(DAYS, paths, CASH, FEE)
    assert marks[2].cash == 0
    assert marks[2].equity == marks[3].equity == D("1099.50")
    assert marks[3].cash == D("599.50")
    assert marks[4].cash == D("8.91")
    assert f.minimum_opening_cash(DAYS, paths, FEE) == CASH
    unpaid = replace(a, events=(replace(event, credited=None),))
    assert f.minimum_opening_cash(DAYS, [unpaid, b, c], FEE) == D("1042.09")


@pytest.mark.parametrize("due", [None, date(2024, 6, 10)])
def test_post_horizon_proceeds_preserve_equity_but_cannot_pay_for_other_stock(
    due: date | None,
) -> None:
    a, b, c = _switch(END)
    late = replace(a, settlements={BUY: DELIVERY, SALE: due})
    earlier = f.audit_portfolio_funding(DAYS, [a, b, c], D(1500), FEE)
    later = f.audit_portfolio_funding(DAYS, [late, b, c], D(1500), FEE)
    assert earlier[:3] == later[:3]
    assert earlier[-1].equity == later[-1].equity
    assert earlier[-1].cash - later[-1].cash == D("499.50")
    assert f.minimum_opening_cash(DAYS, [late, b, c], FEE) == D("1491.49")


def test_other_class_delivery_cannot_cover_an_unsettled_sale() -> None:
    a, b, _ = _switch(END)
    paths = [replace(a, settlements={BUY: SALE, SALE: CREDIT}), b]
    with pytest.raises(ValueError, match="settled units"):
        f.minimum_opening_cash(DAYS, paths, FEE)
    with pytest.raises(ValueError, match="settled units"):
        f.audit_portfolio_funding(DAYS, paths, D(5000), FEE)


def test_classes_must_be_distinct_and_share_the_same_calendar() -> None:
    a, b, _ = _switch(END)
    for paths in ([], [a, a], [a, replace(b, share_class=" A ")]):
        with pytest.raises(ValueError, match="unique"):
            f.minimum_opening_cash(DAYS, paths, FEE)
    with pytest.raises(ValueError, match="calendar"):
        f.minimum_opening_cash(DAYS, [a, replace(b, prices=dict.fromkeys(DAYS[:-1], D(10)))], FEE)
    with pytest.raises(ValueError, match="without a trade"):
        f.minimum_opening_cash(
            DAYS, [a, replace(b, settlements={BUY: DELIVERY, SALE: CREDIT})], FEE
        )
    flat = replace(b, positions=dict.fromkeys(DAYS, D(0)), settlements={})
    assert f.minimum_opening_cash(DAYS, [flat], FEE) == 0


@given(st.integers(0, 100), st.integers(1, 100), st.integers(1, 100))
def test_minimum_is_tight_and_wealth_conserves_all_fees(bp: int, price: int, size: int) -> None:
    rate = D(bp) / 10000
    a, b, c = _switch(END)
    c = replace(
        c,
        prices=dict.fromkeys(DAYS, D(price)),
        positions={d: D(size if d == END else 0) for d in DAYS},
    )
    paths = [a, b, c]
    need = f.minimum_opening_cash(DAYS, paths, rate)
    marks = f.audit_portfolio_funding(DAYS, paths, need, rate)
    assert marks[-1].equity == need - (1500 + size * price) * rate
    with pytest.raises(ValueError, match="insufficient cash"):
        f.audit_portfolio_funding(DAYS, paths, need - D(".01"), rate)
    solo = f.audit_funding("A", DAYS, a.prices, a.positions, a.settlements, [], need, rate)
    combined = f.audit_portfolio_funding(DAYS, [a], need, rate)
    for mark, group in zip(solo, combined, strict=True):
        assert (mark.cash, mark.fee, mark.equity) == (group.cash, group.fee, group.equity)
        row = group.holdings[0]
        assert (mark.dividend, mark.units, mark.settled_units, mark.sale_claim) == (
            row.dividend,
            row.units,
            row.settled_units,
            row.sale_claim,
        )
