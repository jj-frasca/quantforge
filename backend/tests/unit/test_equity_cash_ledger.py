"""A page's cash, debt and claims must trace to dated items, each counted once (ADR-512)."""

import copy
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from app.research.equity.cash_ledger import Ledger, reconcile
from app.research.equity.scenario import DossierInputs

EQUITY_PAGES = Path(__file__).resolve().parents[3] / "docs" / "equity"
SOURCE = {"url": "https://www.sec.gov/x", "as_of": "2026-09-30", "filed": "2026-11-05"}
LATER = {"url": "https://www.sec.gov/y", "as_of": "2026-11-20", "filed": "2026-12-07"}


def _inputs(cash: float, debt: float, claims: dict[str, float], interest: float = 0.0) -> Any:
    case = {"revenue_growth": 0.0, "final_margin": 0.1, "exit_multiple": 10}
    return DossierInputs.model_validate(
        {
            "symbol": "TEST",
            "price": 10.0,
            "price_date": "2026-12-24",
            "shares": 10.0,
            "cash": cash,
            "debt": debt,
            "after_tax_interest": interest,
            "revenue": 100.0,
            "current_margin": 0.1,
            "years": 3,
            "index_return": 0.08,
            "required_return": 0.1,
            "cases": {name: {**case, "claims": amount} for name, amount in claims.items()},
        }
    )


def _item(name: str, place: str, amount: Any, **more: Any) -> dict[str, Any]:
    row = {"id": name, "place": place, "amount": amount, "status": "reported", "source": SOURCE}
    return {**row, **more}


def _modeled(name: str, amount: Any, **more: Any) -> dict[str, Any]:
    return _item(name, "claims", amount, status="modeled", source=None, note="why", **more)


def _run(items: list[dict[str, Any]], inputs: Any, **more: Any) -> Any:
    raw = {"unit": "USD millions", "period_end": "2026-09-30", "items": items, **more}
    return reconcile(Ledger.model_validate(raw), inputs)


def _deal_items() -> list[dict[str, Any]]:
    return [
        _item("cash on hand", "cash", 179),
        _item("building sold", "cash", 16, status="settled", source=LATER, event="building"),
        _item(
            "payment", "cash", 159, status="pending", source=LATER, deal="built", side="proceeds"
        ),
        _modeled("no payment", {"bear": 159, "base": 0}, adjusts="payment"),
        _modeled("stake kept", {"bear": -80, "base": 0}, deal="built", side="stake"),
        _modeled("poor purchases", {"bear": 0, "base": 40}),
    ]


DEAL = {"deals": {"built": {"bear": "fails", "base": "closes"}}}
DEAL_INPUTS = _inputs(354, 0, {"bear": 79, "base": 40})


def test_pending_deal_is_counted_once_in_each_case() -> None:
    found = _run(_deal_items(), DEAL_INPUTS, **DEAL, unknowns=["cash used since September"])
    assert found["cash_by_status"] == {"reported": 179, "settled": 16, "pending": 159}
    assert found["net_cash_after_claims"] == {"bear": 275, "base": 314}
    assert found["unknowns"] == ["cash used since September"]


def test_failed_deal_may_not_keep_its_payment() -> None:
    items = _deal_items()
    items[3]["amount"] = {"bear": 100, "base": 0}
    with pytest.raises(ValueError, match=r"bear.*built fails.*payment"):
        _run(items, _inputs(354, 0, {"bear": 20, "base": 40}), **DEAL)


def test_closed_deal_may_not_also_keep_the_stake() -> None:
    items = _deal_items()
    items[4]["amount"] = {"bear": -80, "base": -30}
    with pytest.raises(ValueError, match=r"base.*built closes.*stake"):
        _run(items, _inputs(354, 0, {"bear": 79, "base": 10}), **DEAL)


def test_closed_deal_must_count_its_payment() -> None:
    items = _deal_items()
    items[3]["amount"] = 159
    with pytest.raises(ValueError, match=r"base.*built closes.*payment"):
        _run(items, _inputs(354, 0, {"bear": 79, "base": 199}), **DEAL)


def test_failed_deal_needs_a_stated_stake() -> None:
    items = [row for row in _deal_items() if row["id"] != "stake kept"]
    with pytest.raises(ValueError, match=r"built.*one proceeds item and one stake item"):
        _run(items, _inputs(354, 0, {"bear": 159, "base": 40}), **DEAL)


def test_deal_needs_an_outcome_for_every_case() -> None:
    with pytest.raises(ValueError, match="built has no outcome for base"):
        _run(_deal_items(), DEAL_INPUTS, deals={"built": {"bear": "fails"}})


def test_pending_money_may_not_be_called_reported() -> None:
    items = _deal_items()
    items[2]["status"] = "reported"
    with pytest.raises(ValidationError, match="deal"):
        _run(items, DEAL_INPUTS, **DEAL)


def test_pending_money_needs_a_deal() -> None:
    with pytest.raises(ValidationError, match="deal"):
        _run([_item("refund", "cash", 5, status="pending")], _inputs(5, 0, {"base": 0}))


def test_supplier_finance_counts_as_a_claim_with_its_parts() -> None:
    owed = _item(
        "supplier finance",
        "claims",
        94,
        parts={"in accounts payable": 19, "in other current liabilities": 75},
        aliases=["SupplierFinanceProgramObligationCurrent"],
    )
    found = _run([owed, _item("bills", "working capital", 2000)], _inputs(0, 0, {"base": 94}))
    assert found["net_cash_after_claims"] == {"base": -94}


def test_ordinary_bills_cost_nothing_extra() -> None:
    found = _run([_item("bills", "working capital", 2000)], _inputs(0, 0, {"base": 0}))
    assert found["net_cash_after_claims"] == {"base": 0}


@pytest.mark.parametrize(
    "second",
    [
        _item("Supplier Finance ", "working capital", 94),
        _item("bank program", "claims", 94, aliases=["supplier finance"]),
        _item("in accounts payable", "claims", 19),
    ],
)
def test_the_same_debt_may_not_appear_twice(second: dict[str, Any]) -> None:
    first = _item("supplier finance", "claims", 94, parts={"in accounts payable": 19, "rest": 75})
    with pytest.raises(ValidationError, match="appears twice"):
        _run([first, second], _inputs(0, 0, {"base": 188}))


def test_parts_must_add_up() -> None:
    bad = _item("supplier finance", "claims", 94, parts={"a": 19, "b": 74})
    with pytest.raises(ValidationError, match="parts add up to 93"):
        _run([bad], _inputs(0, 0, {"base": 94}))


def test_debt_net_of_issue_costs_is_allowed() -> None:
    debt = _item("notes", "debt", 2352, parts={"principal": 2383, "issue costs": -31})
    cash = _item("cash", "cash", 886)
    found = _run([debt, cash], _inputs(886, 2352, {"base": 0}, interest=190))
    assert found["net_cash_after_claims"] == {"base": -1466}


def test_bills_paid_down_are_charged_once_and_capped() -> None:
    bills = _item("bills", "working capital", 94)
    paid = _modeled("banks stop", 94, adjusts="bills")
    assert _run([bills, paid], _inputs(0, 0, {"base": 94}))["net_cash_after_claims"] == {
        "base": -94
    }
    with pytest.raises(ValueError, match=r"banks stop.*more than bills"):
        _run([bills, _modeled("banks stop", 95, adjusts="bills")], _inputs(0, 0, {"base": 95}))


def test_two_adjustments_may_not_exceed_their_item() -> None:
    rows = [
        _item("cash", "cash", 100),
        _modeled("held abroad", 60, adjusts="cash"),
        _modeled("needed to run", 50, adjusts="cash"),
    ]
    with pytest.raises(ValueError, match="more than cash"):
        _run(rows, _inputs(100, 0, {"base": 110}))


@pytest.mark.parametrize(("target", "word"), [("nothing", "unknown item"), ("debt", "adjust")])
def test_adjustment_needs_a_cash_or_bills_item(target: str, word: str) -> None:
    rows = [_item("debt", "debt", 10), _modeled("x", 1, adjusts=target)]
    with pytest.raises(ValidationError, match=word):
        _run(rows, _inputs(0, 10, {"base": 1}, interest=1))


@pytest.mark.parametrize(
    ("status", "as_of", "filed", "word"),
    [
        ("reported", "2026-09-30", "2026-12-25", "after the price date"),
        ("reported", "2026-06-30", "2026-08-01", "balance sheet date"),
        ("settled", "2026-09-30", "2026-11-05", "after the balance sheet"),
        ("reported", "2026-09-30", "2026-09-29", "before its own date"),
    ],
)
def test_dates_are_checked(status: str, as_of: str, filed: str, word: str) -> None:
    source = {"url": "https://www.sec.gov/x", "as_of": as_of, "filed": filed}
    more = {"event": "sale"} if status == "settled" else {}
    with pytest.raises(ValueError, match=word):
        _run(
            [_item("cash", "cash", 5, status=status, source=source, **more)],
            _inputs(5, 0, {"base": 0}),
        )


@pytest.mark.parametrize(
    ("cash", "debt", "claims", "word"),
    [
        (101, 50, 7, "cash"),
        (100, 51, 7, "debt"),
        (100, 50, 8, "claims in base"),
    ],
)
def test_totals_must_match(cash: float, debt: float, claims: float, word: str) -> None:
    rows = [_item("c", "cash", 100), _item("d", "debt", 50), _item("p", "claims", 7)]
    with pytest.raises(ValueError, match=word):
        _run(rows, _inputs(cash, debt, {"base": claims}, interest=1))


def test_missing_case_amount_is_refused() -> None:
    with pytest.raises(ValueError, match="fines has no amount for bear"):
        _run([_modeled("fines", {"base": 5})], _inputs(0, 0, {"base": 5, "bear": 5}))


def test_cash_may_not_differ_between_cases() -> None:
    with pytest.raises(ValidationError, match="same in every case"):
        _run([_item("cash", "cash", {"base": 5})], _inputs(5, 0, {"base": 0}))


@pytest.mark.parametrize(
    ("change", "word"),
    [
        ({"source": None}, "source"),
        ({"status": "modeled", "source": None}, "note"),
        ({"status": "settled", "source": LATER}, "event"),
        ({"status": "modeled", "source": None, "note": "x"}, "claims"),
    ],
)
def test_every_status_needs_its_evidence(change: dict[str, Any], word: str) -> None:
    with pytest.raises(ValidationError, match=word):
        _run([_item("cash", "cash", 5, **change)], _inputs(5, 0, {"base": 0}))


def test_only_claims_and_settled_items_may_be_negative() -> None:
    with pytest.raises(ValidationError, match="negative"):
        _run([_item("cash", "cash", -5)], _inputs(0, 0, {"base": 0}))


LOAN: dict[str, Any] = {
    "id": "bank loan",
    "principal": 1000.0,
    "matures": "2031-06-30",
    "margin": 0.02,
    "floating_rate": 0.04,
    "floating_assumed_through": "2029-12-24",
    "hedges": [{"notional": 600.0, "fixed_rate": 0.02, "expires": "2027-12-31"}],
}


def _loan_run(loan: dict[str, Any], interest: float) -> Any:
    rows = [_item("bank loan", "debt", 1000)]
    plan = {"tax_rate": 0.25, "why": "forward rates", "loans": [loan]}
    return _run(rows, _inputs(0, 1000, {"base": 0}, interest=interest), interest=plan)


def test_hedge_ends_before_the_loan() -> None:
    hedged = (date(2027, 12, 31) - date(2026, 12, 24)).days
    total = (date(2029, 12, 24) - date(2026, 12, 24)).days
    gross = 1000 * 0.06 - 600 * 0.02 * hedged / total
    found = _loan_run(LOAN, gross * 0.75)
    assert found["interest"]["average_after_tax"] == pytest.approx(gross * 0.75)
    assert found["interest"]["average_hedge_income"] == pytest.approx(600 * 0.02 * hedged / total)
    with pytest.raises(ValueError, match="interest"):
        _loan_run(LOAN, 1000 * 0.06 * 0.75 - 600 * 0.02 * 0.75)


@pytest.mark.parametrize(
    ("change", "word"),
    [
        ({"floating_assumed_through": "2028-12-24"}, "floating rate.*runs out"),
        ({"floating_assumed_through": None}, "floating rate.*runs out"),
        ({"matures": "2028-06-30"}, "matures.*next step"),
        ({"hedges": [{"notional": 1001.0, "fixed_rate": 0.02, "expires": "2027-12-31"}]}, "hedge"),
        ({"fixed_rate": 0.05}, "either"),
        ({"id": "other loan"}, "other loan is not a debt item"),
    ],
)
def test_loan_gaps_are_refused(change: dict[str, Any], word: str) -> None:
    with pytest.raises(ValueError, match=word):
        _loan_run({**copy.deepcopy(LOAN), **change}, 40)


def _fixed(**change: Any) -> dict[str, Any]:
    return {
        "id": "bank loan",
        "principal": 1000.0,
        "matures": "2028-06-24",
        "fixed_rate": 0.05,
        **change,
    }


def test_matured_loan_is_settled_once_or_refinanced() -> None:
    total = (date(2029, 12, 24) - date(2026, 12, 24)).days
    alive = (date(2028, 6, 24) - date(2026, 12, 24)).days
    repaid = 1000 * 0.05 * alive / total * 0.75
    found = _loan_run(_fixed(at_maturity="repaid"), repaid)
    assert found["interest"]["average_after_tax"] == pytest.approx(repaid)
    assert found["net_cash_after_claims"] == {"base": -1000}
    renewed = (1000 * 0.05 * alive + 1000 * 0.09 * (total - alive)) / total * 0.75
    found = _loan_run(_fixed(at_maturity="refinanced", next_rate=0.09), renewed)
    assert found["interest"]["average_after_tax"] == pytest.approx(renewed)
    with pytest.raises(ValueError, match="next step"):
        _loan_run(_fixed(at_maturity="refinanced"), renewed)


@given(
    cash=st.integers(0, 10_000),
    debt=st.integers(1, 10_000),
    claims=st.integers(0, 10_000),
    wrong=st.integers(-50, 50),
)
def test_only_exact_totals_pass(cash: int, debt: int, claims: int, wrong: int) -> None:
    rows = [_item("c", "cash", cash), _item("d", "debt", debt), _modeled("p", claims)]
    inputs = _inputs(cash, debt + abs(wrong), {"base": claims}, interest=1)
    if wrong:
        with pytest.raises(ValueError, match="debt"):
            _run(rows, inputs)
    else:
        assert _run(rows, inputs)["net_cash_after_claims"] == {"base": cash - debt - claims}


def test_every_published_ledger_matches_its_page() -> None:
    for path in EQUITY_PAGES.glob("*/ledger.json"):
        ledger = Ledger.model_validate_json(path.read_text())
        for inputs in path.parent.glob("inputs*.json"):
            reconcile(ledger, DossierInputs.model_validate_json(inputs.read_text()))


def _redemption(cash: float | None, **more: Any) -> Any:
    rows = [
        _item("cash", "cash", 100),
        _item("notes", "debt", 100),
        _item(
            "part repaid", "debt", -25, status="settled", source=LATER, event="r", adjusts="notes"
        ),
    ]
    if cash is not None:
        rows.append(_item("paid", "cash", cash, status="settled", source=LATER, event="r"))
    inputs = _inputs(100 + (cash or 0), 75, {"base": 0}, interest=1)
    return _run(rows, inputs, **more)


def test_repayment_equals_the_debt_and_its_stated_costs() -> None:
    costs = {"event_costs": {"r": {"premium": 1}}}
    assert _redemption(-26, **costs)["net_cash_after_claims"] == {"base": -1}
    assert _redemption(-25)["net_cash_after_claims"] == {"base": 0}


@pytest.mark.parametrize("cash", [26, 0, -26, -24, None])
def test_wrong_or_unexplained_repayment_is_refused(cash: float | None) -> None:
    with pytest.raises(ValidationError, match="r changes debt"):
        _redemption(cash)


def test_refinancing_counts_both_loans_and_the_cash_left() -> None:
    def leg(name: str, place: str, amount: float, **more: Any) -> dict[str, Any]:
        return _item(name, place, amount, status="settled", source=LATER, event="swap", **more)

    rows = [
        _item("cash", "cash", 50),
        _item("old", "debt", 90),
        leg("old repaid", "debt", -90, adjusts="old"),
        leg("new", "debt", 100),
        leg("cash left", "cash", 8),
    ]
    inputs = _inputs(58, 100, {"base": 0}, interest=5)
    found = _run(rows, inputs, event_costs={"swap": {"fees": 2}})
    assert found["net_cash_after_claims"] == {"base": -42}


def test_both_sides_of_a_repayment_share_a_date() -> None:
    other = {**LATER, "as_of": "2026-11-21"}
    rows = [
        _item("cash", "cash", 100),
        _item("notes", "debt", 100),
        _item("cut", "debt", -25, status="settled", source=LATER, event="r", adjusts="notes"),
        _item("paid", "cash", -25, status="settled", source=other, event="r"),
    ]
    with pytest.raises(ValidationError, match="different dates"):
        _run(rows, _inputs(75, 75, {"base": 0}, interest=1))


def test_a_debt_cut_names_its_debt_and_cannot_exceed_it() -> None:
    cut = _item("cut", "debt", -25, status="settled", source=LATER, event="r")
    paid = _item("paid", "cash", -25, status="settled", source=LATER, event="r")
    rows = [_item("cash", "cash", 100), _item("notes", "debt", 20), _item("bank", "debt", 80)]
    inputs = _inputs(75, 75, {"base": 0}, interest=1)
    with pytest.raises(ValidationError, match="must name the debt"):
        _run([*rows, cut, paid], inputs)
    with pytest.raises(ValidationError, match="more than notes"):
        _run([*rows, {**cut, "adjusts": "notes"}, paid], inputs)


def test_costs_need_an_event_that_changes_debt() -> None:
    with pytest.raises(ValidationError, match="nothing"):
        _run(
            [_item("cash", "cash", 5)],
            _inputs(5, 0, {"base": 0}),
            event_costs={"nothing": {"fees": 1}},
        )


def test_deal_proceeds_may_only_be_cash() -> None:
    rows = [
        _item("due", "debt", 100, status="pending", source=LATER, deal="d", side="proceeds"),
        _modeled("stake", 0, deal="d", side="stake"),
    ]
    with pytest.raises(ValidationError, match=r"pending.*cash"):
        _run(rows, _inputs(0, 100, {"base": 0}, interest=1), deals={"d": {"base": "closes"}})


def test_the_summary_separates_booked_cash() -> None:
    assert _run(_deal_items(), DEAL_INPUTS, **DEAL)["booked_cash"] == 195


SIMPLE = {"id": "bank loan", "principal": 100.0, "matures": "2031-06-30", "fixed_rate": 0.05}


def _plan(debts: list[dict[str, Any]], loans: list[dict[str, Any]], interest: float) -> Any:
    total = sum(row["amount"] for row in debts)
    plan = {"tax_rate": 0.0, "why": "stated rates", "loans": loans}
    return _run(debts, _inputs(0, total, {"base": 0}, interest=interest), interest=plan)


BANK = _item("bank loan", "debt", 100)


def test_every_debt_has_one_loan_of_the_same_size() -> None:
    assert _plan([BANK], [SIMPLE], 5)["interest"]["average_after_tax"] == pytest.approx(5)
    with pytest.raises(ValueError, match="listed twice"):
        _plan([BANK], [SIMPLE, SIMPLE], 10)
    with pytest.raises(ValueError, match="principal is 10, but the debt is 100"):
        _plan([BANK], [{**SIMPLE, "principal": 10.0}], 0.5)
    with pytest.raises(ValueError, match="no loan is listed for second"):
        _plan([BANK, _item("second", "debt", 100)], [SIMPLE], 5)


def test_book_value_may_differ_from_principal_only_if_stated() -> None:
    bank = _item("bank loan", "debt", 97)
    with pytest.raises(ValueError, match="principal is 100, but the debt is 97"):
        _plan([bank], [SIMPLE], 5)
    assert _plan([bank], [{**SIMPLE, "book_difference": -3.0}], 5)["interest"]


def test_a_part_repaid_loan_uses_what_is_left() -> None:
    rows = [
        _item("cash", "cash", 100),
        BANK,
        _item("cut", "debt", -25, status="settled", source=LATER, event="r", adjusts="bank loan"),
        _item("paid", "cash", -25, status="settled", source=LATER, event="r"),
    ]
    plan = {"tax_rate": 0.0, "why": "stated", "loans": [{**SIMPLE, "principal": 75.0}]}
    inputs = _inputs(75, 75, {"base": 0}, interest=3.75)
    assert _run(rows, inputs, interest=plan)["interest"]["principal_listed"] == 75


def test_a_loan_that_already_matured_is_refused() -> None:
    old = {**SIMPLE, "matures": "2026-11-30", "at_maturity": "refinanced", "next_rate": 0.05}
    with pytest.raises(ValueError, match="matured before the price date"):
        _plan([BANK], [old], 5)


FEE = {
    "facility_id": "2024 revolver",
    "commitment": 700,
    "other_usage": 100,
    "rate": 0.0025,
    "day_basis": 360,
    "expires": SIMPLE["matures"],
    "source": SOURCE,
    "rate_excludes_fee": True,
    "scenario": "Hold draw, facility usage and pricing flat.",
}


def test_unused_fee_reconciles_face_draw_without_changing_borrowed_principal() -> None:
    loan = {**SIMPLE, "book_difference": -3, "commitment_fee": FEE}
    debt = _item("bank loan", "debt", 97)
    fee = 500 * 0.0025 * 1096 / 360 / 3
    found = _plan([debt], [loan], 5 + fee)["interest"]
    assert found["average_commitment_fee"] == pytest.approx(fee)
    assert found["principal_listed"] == 100
    assert found["average_before_hedges"] == 5
    with pytest.raises(ValueError, match="loans average"):
        _plan([debt], [loan], 5)


@pytest.mark.parametrize(
    ("change", "error"),
    [
        ({"source": {**SOURCE, "filed": "2026-12-25"}}, "filed after"),
        ({"rate_excludes_fee": False}, "must exclude"),
        ({"other_usage": 601}, "usage exceeds"),
        ({"expires": "2030-12-31"}, "expire at maturity"),
        ({"rate": -0.01}, "rate"),
        ({"day_basis": 366}, "day_basis"),
        ({"scenario": " "}, "scenario"),
    ],
)
def test_fee_requires_consistent_dated_terms(change: dict[str, Any], error: str) -> None:
    with pytest.raises(ValueError, match=error):
        _plan([BANK], [{**SIMPLE, "commitment_fee": {**FEE, **change}}], 5)


def test_fee_is_not_repeated_across_loans() -> None:
    loan = {**SIMPLE, "commitment_fee": FEE}
    with pytest.raises(ValueError, match="duplicate facility"):
        _plan([BANK, _item("other", "debt", 100)], [loan, {**loan, "id": "other"}], 10)


def test_fee_stops_at_repayment_and_cannot_roll_into_replacement() -> None:
    expires = "2027-12-24"
    loan = {
        **SIMPLE,
        "matures": expires,
        "at_maturity": "repaid",
        "commitment_fee": {**FEE, "expires": expires, "day_basis": 365},
    }
    result = _plan([BANK], [loan], 5 * 365 / 1096 + 1.25 / 3)
    assert result["interest"]["average_commitment_fee"] == pytest.approx(1.25 / 3)
    with pytest.raises(ValueError, match="refinanced commitment"):
        _plan([BANK], [{**loan, "at_maturity": "refinanced", "next_rate": 0.06}], 6)


def test_fee_on_hedged_draw_is_taxed_once_even_at_horizon_maturity() -> None:
    end = "2029-12-24"
    fee = {**FEE, "commitment": 1600, "expires": end}
    loan = {**LOAN, "matures": end, "commitment_fee": fee}
    hedge_days = (date(2027, 12, 31) - date(2026, 12, 24)).days
    expected = (60 - 12 * hedge_days / 1096 + 500 * 0.0025 * 1096 / 360 / 3) * 0.75
    assert _loan_run(loan, expected)["interest"]["average_after_tax"] == pytest.approx(expected)


def test_absent_and_zero_fees_have_distinct_disclosure() -> None:
    assert "average_commitment_fee" not in _plan([BANK], [SIMPLE], 5)["interest"]
    for fee in ({**FEE, "commitment": 200}, {**FEE, "rate": 0}):
        result = _plan([BANK], [{**SIMPLE, "commitment_fee": fee}], 5)
        assert result["interest"]["average_commitment_fee"] == 0


@given(st.integers(0, 599), st.integers(1, 100))
def test_fee_falls_with_usage_by_the_charge_on_one_more_million(used: int, bp: int) -> None:
    def annual(other: int) -> float:
        fee = {**FEE, "rate": bp / 10000, "other_usage": other}
        expected = (600 - other) * bp * 1096 / (10000 * 360 * 3)
        found = _plan([BANK], [{**SIMPLE, "commitment_fee": fee}], 5 + expected)
        return float(found["interest"]["average_commitment_fee"])

    assert annual(used) - annual(used + 1) == pytest.approx(bp * 1096 / (10000 * 360 * 3))


def test_facility_identity_uses_ledger_name_rules() -> None:
    first = {**SIMPLE, "commitment_fee": FEE}
    other = {**SIMPLE, "id": "second", "commitment_fee": {**FEE, "facility_id": "2024 REVOLVER "}}
    with pytest.raises(ValueError, match="duplicate facility"):
        _plan([BANK, _item("second", "debt", 100)], [first, other], 12.54)
