"""What a dossier page may have left out: tax, debts under other names, leaders (FINDING-417/418)."""

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts.company_dossier import main

from app.research.equity.page_checks import (
    borrowing_filings,
    debt_due,
    hidden_debts,
    known_by,
    leader_filings,
    report,
    tax_gap,
)
from app.research.equity.scenario import DossierInputs

INPUTS: dict[str, Any] = {
    "symbol": "EXAMPLE",
    "price_date": "2026-12-21",
    "price": 10,
    "shares": 100,
    "cash": 0,
    "debt": 0,
    "after_tax_interest": 0,
    "revenue": 2000,
    "current_margin": 0.1,
    "years": 1,
    "index_return": 0.08,
    "required_return": 0.1,
    "cases": {"base": {"revenue_growth": 0, "final_margin": 0.1, "exit_multiple": 10, "claims": 0}},
}


def _row(
    end: str, val: float, start: str | None = None, filed: str = "2026-02-01"
) -> dict[str, Any]:
    row: dict[str, Any] = {"end": end, "val": val, "accn": "a", "filed": filed, "form": "10-K"}
    return row | ({"start": start} if start else {})


def _facts(unit: str = "USD", **tags: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "cik": 7,
        "entityName": "Example",
        "facts": {"us-gaap": {tag: {"units": {unit: rows}} for tag, rows in tags.items()}},
    }


def _year(val: float, year: int = 2025) -> dict[str, Any]:
    return _row(f"{year}-12-31", val, f"{year}-01-01", f"{year + 1}-02-01")


def _submissions(*filings: tuple[str, str, str, str]) -> dict[str, Any]:
    form, report, filed, items = (list(c) for c in zip(*filings, strict=True))
    return {
        "cik": "7",
        "tickers": ["EXAMPLE"],
        "filings": {
            "recent": {
                "form": form,
                "reportDate": report,
                "filingDate": filed,
                "items": items,
                "accessionNumber": [f"n{i}" for i in range(len(form))],
            }
        },
    }


ANNUAL = ("10-K", "2025-12-31", "2026-02-01", "")
MODEL = DossierInputs.model_validate(INPUTS)


def test_tax_gap_is_charge_less_payment_over_revenue():
    facts = _facts(IncomeTaxExpenseBenefit=[_year(90e6)], IncomeTaxesPaidNet=[_year(30e6)])
    gap = tax_gap(facts, _submissions(ANNUAL), MODEL)
    assert gap == {
        "basis": "last 12 months",
        "period_end": "2025-12-31",
        "charge": 90.0,
        "paid": 30.0,
        "gap_share_of_dossier_revenue": 0.03,
    }


def test_tax_gap_uses_the_last_shared_full_year_when_payments_are_annual_only():
    charge = [
        _year(90e6),
        _row("2025-06-30", 40e6, "2025-01-01", "2026-08-01"),
        _row("2026-06-30", 80e6, "2026-01-01", "2026-08-01"),
    ]
    facts = _facts(IncomeTaxExpenseBenefit=charge, IncomeTaxesPaid=[_year(50e6)])
    listed = _submissions(("10-Q", "2026-06-30", "2026-08-01", ""), ANNUAL)
    gap = tax_gap(facts, listed, MODEL)
    assert (gap["period_end"], gap["charge"], gap["paid"]) == ("2025-12-31", 90.0, 50.0)
    assert gap["basis"] == "last full year with both"


def test_tax_gap_uses_twelve_months_when_both_are_reported():
    def rows(year: float, before: float, now: float) -> list[dict[str, Any]]:
        return [
            _year(year),
            {**_row("2025-06-30", before, "2025-01-01", "2026-08-01"), "accn": "q"},
            {**_row("2026-06-30", now, "2026-01-01", "2026-08-01"), "accn": "q"},
        ]

    facts = _facts(
        IncomeTaxExpenseBenefit=rows(90e6, 40e6, 50e6), IncomeTaxesPaidNet=rows(60e6, 30e6, 10e6)
    )
    gap = tax_gap(facts, _submissions(("10-Q", "2026-06-30", "2026-08-01", "")), MODEL)
    assert (gap["period_end"], gap["charge"], gap["paid"]) == ("2026-06-30", 100.0, 40.0)


@pytest.mark.parametrize("stale", [[], [_year(50e6, 2021)]])
def test_tax_gap_says_so_when_there_is_no_recent_shared_year(stale):
    tags = {"IncomeTaxesPaidNet": stale} if stale else {}
    facts = _facts(IncomeTaxExpenseBenefit=[_year(90e6)], **tags)
    assert "read" in str(tax_gap(facts, _submissions(ANNUAL), MODEL)["not_found"])


def test_hidden_debts_show_the_newest_amount_under_every_tag():
    facts = _facts(
        SupplierFinanceProgramObligationCurrent=[_row("2024-12-31", 9e6), _row("2025-12-31", 10e6)],
        SupplierFinanceProgramObligation=[_row("2025-06-30", 500e6)],
    )
    found = hidden_debts(facts, _submissions(ANNUAL), MODEL)
    assert found["supplier_finance"] == [
        {
            "tag": "SupplierFinanceProgramObligationCurrent",
            "period_end": "2025-12-31",
            "accession": "a",
            "amount": 10.0,
            "share_of_market_value": 0.01,
        },
        {
            "tag": "SupplierFinanceProgramObligation",
            "period_end": "2025-06-30",
            "accession": "a",
            "amount": 500.0,
            "share_of_market_value": 0.5,
        },
    ]
    assert found["pension"] == []


@pytest.mark.parametrize(
    "tag",
    [
        "ContractWithCustomerLiability",
        "ContractWithCustomerLiabilityCurrent",
        "ContractWithCustomerLiabilityNoncurrent",
        "CustomerAdvancesCurrent",
        "CustomerDepositsCurrent",
    ],
)
def test_hidden_debts_show_what_customers_paid_in_advance(tag):
    found = hidden_debts(_facts(**{tag: [_row("2025-12-31", 270e6)]}), _submissions(ANNUAL), MODEL)
    assert [(row["tag"], row["share_of_market_value"]) for row in found["customer_advances"]] == [
        (tag, 0.27)
    ]


def test_hidden_debts_ignore_old_amounts():
    old = _facts(MinorityInterest=[_row("2022-12-31", 90e6)])
    assert hidden_debts(old, _submissions(ANNUAL), MODEL)["minority_interest"] == []


def test_a_later_filing_replaces_the_amount_for_the_same_date():
    rows = [_row("2025-12-31", 70e6, filed="2026-08-01"), _row("2025-12-31", 90e6)]
    found = hidden_debts(_facts(MinorityInterest=rows), _submissions(ANNUAL), MODEL)
    assert [row["amount"] for row in found["minority_interest"]] == [70.0]


@given(st.floats(1e3, 1e12), st.floats(0.01, 1e4))
def test_share_of_market_value_scales_with_amount_over_price(amount, price):
    model = DossierInputs.model_validate(INPUTS | {"price": price})
    facts = _facts(MinorityInterest=[_row("2025-12-31", amount)])
    [found] = hidden_debts(facts, _submissions(ANNUAL), model)["minority_interest"]
    assert found["share_of_market_value"] == pytest.approx(amount / 1e6 / (price * 100))


def _known(facts: dict[str, Any], *filings: tuple[str, str, str, str]) -> Any:
    return known_by(facts, _submissions(ANNUAL, *filings), date(2026, 12, 21))


@given(st.dates(date(2025, 12, 31), date(2028, 1, 1)))
def test_nothing_filed_after_the_day_is_used(filed):
    rows = [_row("2025-12-31", 60e6, filed="2025-12-31"), _row("2025-12-31", 200e6, filed="x")]
    rows[1] |= {"filed": filed.isoformat(), "accn": "later"}
    facts, _, _ = _known(_facts(MinorityInterest=rows))
    kept = facts["facts"]["us-gaap"]["MinorityInterest"]["units"]["USD"]
    assert len(kept) == (2 if filed <= date(2026, 12, 21) else 1)


def test_a_report_filed_after_the_day_does_not_move_the_latest_period():
    _, submissions, _ = _known(_facts(), ("10-K", "2026-12-31", "2027-02-01", ""))
    assert submissions["filings"]["recent"]["reportDate"] == ["2025-12-31"]


def test_other_currencies_are_dropped_so_tax_is_never_compared_across_them():
    facts = _facts("EUR", IncomeTaxExpenseBenefit=[_year(90e6)])
    facts["facts"]["us-gaap"] |= _facts(IncomeTaxesPaidNet=[_year(30e6)])["facts"]["us-gaap"]
    kept, submissions, _ = _known(facts)
    assert list(kept["facts"]["us-gaap"]) == ["IncomeTaxesPaidNet"]
    assert "not_found" in tax_gap(kept, submissions, MODEL)


@pytest.mark.parametrize("values", [(60e6, 90e6), (90e6, 60e6)])
def test_a_filing_that_contradicts_itself_is_reported_not_guessed(values):
    rows = [_row("2025-12-31", v) for v in values]
    kept, _, conflicting = _known(_facts(MinorityInterest=rows))
    assert kept["facts"]["us-gaap"] == {}
    assert conflicting == ["MinorityInterest"]


def test_report_flags_a_symbol_that_is_not_the_filers():
    model = DossierInputs.model_validate(INPUTS | {"symbol": "OTHER"})
    assert report(_facts(), _submissions(ANNUAL), model)["symbol_matches_filer"] is False
    assert report(_facts(), _submissions(ANNUAL), MODEL)["symbol_matches_filer"] is True


MATURITIES = "LongTermDebtMaturitiesRepaymentsOfPrincipal"


def test_debt_due_adds_three_years_at_the_newest_date_and_what_could_repay_it():
    facts = _facts(
        **{
            f"{MATURITIES}InNextTwelveMonths": [_row("2025-12-31", 10e6)],
            f"{MATURITIES}InYearTwo": [_row("2024-12-31", 999e6), _row("2025-12-31", 20e6)],
            f"{MATURITIES}InYearThree": [_row("2025-12-31", 300e6)],
            f"{MATURITIES}InYearFour": [_row("2025-12-31", 5000e6)],
        }
    )
    model = DossierInputs.model_validate(
        INPUTS | {"cash": 50, "debt": 500, "after_tax_interest": 25}
    )
    assert debt_due(facts, _submissions(ANNUAL), model) == {
        "period_end": "2025-12-31",
        "due_by_year": [10.0, 20.0, 300.0],
        "due_in_years_shown": 330.0,
        "every_year_shown": True,
        "cash_and_three_years_of_earnings": 575.0,
    }


def test_debt_due_never_counts_the_first_year_twice():
    first = ("InNextTwelveMonths", "RemainderOfFiscalYear")
    facts = _facts(**{MATURITIES + part: [_row("2025-12-31", 40e6)] for part in first})
    found = debt_due(facts, _submissions(ANNUAL), MODEL)
    assert found is not None
    assert found["due_by_year"] == [40.0, None, None]
    assert found["every_year_shown"] is False


def test_debt_due_is_none_without_a_recent_table():
    facts = _facts(**{f"{MATURITIES}InYearTwo": [_row("2021-12-31", 40e6)]})
    assert debt_due(facts, _submissions(ANNUAL), MODEL) is None


def test_leader_filings_list_item_502_in_the_year_before_the_price():
    listed = _submissions(
        ("8-K", "2026-11-02", "2026-11-04", "5.02,9.01"),
        ("8-K/A", "2026-10-02", "2026-10-04", "5.02"),
        ("8-K", "2026-09-02", "2026-09-04", "2.02"),
        ("8-K", "2025-11-02", "2025-11-04", "5.02"),
        ("8-K", "2026-12-22", "2026-12-23", "5.02"),
        ANNUAL,
    )
    assert leader_filings(listed, MODEL) == [
        {"filed": "2026-11-04", "accession": "n0"},
        {"filed": "2026-10-04", "accession": "n1"},
    ]


def test_borrowing_filings_list_item_203_after_the_newest_report_ends():
    listed = _submissions(
        ("8-K", "2026-12-11", "2026-12-14", "1.01,2.03,9.01"),
        ("8-K", "2026-11-04", "2026-11-05", "1.01"),
        ("8-K", "2026-12-22", "2026-12-23", "2.03"),
        ("10-Q", "2026-09-30", "2026-11-04", ""),
        ("8-K", "2026-09-28", "2026-09-30", "2.03"),
        ANNUAL,
    )
    assert borrowing_filings(listed, MODEL) == [{"filed": "2026-12-14", "accession": "n0"}]


def _saved(tmp_path: Path, cik: int = 7) -> list[str]:
    facts = _facts(IncomeTaxExpenseBenefit=[_year(90e6)]) | {"cik": cik}
    contents = {"f.json": facts, "s.json": _submissions(ANNUAL), "inputs.json": INPUTS}
    for name, content in contents.items():
        (tmp_path / name).write_text(json.dumps(content))
    return ["check", *(str(tmp_path / name) for name in contents)]


def test_check_command_prints_and_writes_nothing(tmp_path, capsys):
    argv = _saved(tmp_path)
    before = sorted(tmp_path.iterdir())
    main(argv)
    printed = json.loads(capsys.readouterr().out)
    assert printed["filed_by"] == "2026-12-21"
    assert "not_found" in printed["tax"]
    assert sorted(tmp_path.iterdir()) == before


def test_check_command_refuses_another_companys_filing_list(tmp_path):
    with pytest.raises(SystemExit, match="different companies"):
        main(_saved(tmp_path, cik=8))


@pytest.mark.parametrize("ambiguous", [False, True])
def test_check_refuses_same_end_tax_periods_with_distinct_starts(tmp_path, capsys, ambiguous):
    argv = _saved(tmp_path)
    paid = [_year(30e6) | {"start": "2025-01-08"}]
    if ambiguous:
        paid.append(_year(30e6))
    Path(argv[1]).write_text(
        json.dumps(_facts(IncomeTaxExpenseBenefit=[_year(90e6)], IncomeTaxesPaidNet=paid))
    )
    main(argv)
    assert "not_found" in json.loads(capsys.readouterr().out)["tax"]


def _tax_periods(start="2026-01-01", prior="2025-01-01", prior_end="2025-06-30"):
    return [
        _year(60e6),
        _row(prior_end, 30e6, prior, "2026-08-01") | {"accn": "q"},
        _row("2026-06-30", 10e6, start, "2026-08-01") | {"accn": "q"},
    ]


@pytest.mark.parametrize(
    "changed,both",
    [
        ({"prior_end": "2025-07-01"}, False),
        ({"start": "2026-01-02"}, False),
        ({"start": "2026-01-02"}, True),
        ({"start": "2025-12-31"}, True),
        ({"prior": "2025-01-02"}, True),
    ],
)
def test_unmatched_or_broken_interim_legs_use_valid_annual_only(changed, both):
    facts = _facts(
        IncomeTaxExpenseBenefit=_tax_periods(**changed) if both else _tax_periods(),
        IncomeTaxesPaidNet=_tax_periods(**changed),
    )
    listed = _submissions(("10-Q", "2026-06-30", "2026-08-01", ""), ANNUAL)
    gap = tax_gap(facts, listed, MODEL)
    assert gap["basis"] == "last full year with both"
    assert (gap["period_start"], gap["period_end"]) == ("2025-01-01", "2025-12-31")
    assert gap["charge"] == gap["paid"] == 60


def test_tax_fallback_never_uses_a_period_beyond_submissions():
    future = [_year(50e6, 2026)]
    facts = _facts(IncomeTaxExpenseBenefit=future, IncomeTaxesPaidNet=future)
    assert "not_found" in tax_gap(facts, _submissions(ANNUAL), MODEL)


def test_tax_accepts_duplicate_53_week_year_and_keeps_filing_cutoff():
    rows = [
        _row("2026-01-03", 60e6, "2024-12-29"),
        _row("2026-01-03", 60e6, "2024-12-29"),
        _row("2025-06-28", 30e6, "2024-12-29", "2026-08-01") | {"accn": "q"},
        _row("2026-07-04", 10e6, "2026-01-04", "2026-08-01") | {"accn": "q"},
    ]
    later = rows[-1] | {"filed": "2026-09-01", "val": 99e6, "accn": "later"}
    raw = _facts(IncomeTaxExpenseBenefit=rows, IncomeTaxesPaidNet=[*rows, later])
    listed = _submissions(("10-Q", "2026-07-04", "2026-08-01", ""))
    facts, filings, _ = known_by(raw, listed, date(2026, 8, 1))
    gap = tax_gap(facts, filings, MODEL)
    assert gap["basis"] == "last 12 months"
    assert gap["charge"] == gap["paid"] == 40


def test_future_year_cannot_be_used_as_the_base_of_a_trailing_pair():
    rows = [
        _year(60e6),
        _row("2025-09-30", 20e6, "2026-01-01") | {"accn": "q"},
        _row("2024-09-30", 15e6, "2025-01-01") | {"accn": "q"},
    ]
    facts = _facts(IncomeTaxExpenseBenefit=rows, IncomeTaxesPaidNet=rows)
    listed = _submissions(("10-Q", "2025-09-30", "2025-11-01", ""))
    assert "not_found" in tax_gap(facts, listed, MODEL)


def test_check_lists_same_day_results_separately_from_borrowing(tmp_path, capsys):
    argv = _saved(tmp_path)
    filings = _submissions(
        ("8-K", "2026-11-19", "2026-11-19", "2.02,9.01"),
        ("8-K", "2026-11-18", "2026-11-19", "1.01,2.01,2.03,9.01"),
        ("10-K", "2026-09-30", "2026-11-19", ""),
    )
    filings["filings"]["recent"]["accessionNumber"] = [
        "0001032220-26-000048",
        "0001032220-26-000052",
        "0001032220-26-000056",
    ]
    Path(argv[2]).write_text(json.dumps(filings))
    before = {p: p.read_bytes() for p in tmp_path.iterdir()}
    main(argv)
    printed = json.loads(capsys.readouterr().out)
    assert printed["results_filings"] == [
        {"filed": "2026-11-19", "accession": "0001032220-26-000048"}
    ]
    assert printed["borrowing_filings"] == [
        {"filed": "2026-11-19", "accession": "0001032220-26-000052"}
    ]
    assert {p: p.read_bytes() for p in tmp_path.iterdir()} == before


def test_results_candidates_use_exact_items_forms_and_known_fiscal_end():
    listed = _submissions(
        ("8-K/A", "2026-08-31", "2026-12-21", "9.01, 2.02 , 2.02 "),
        ("8-K", "2026-10-31", "2026-11-01", "2.02,2.03"),
        ("8-K", "2026-10-01", "2026-10-02", "12.02,2.020"),
        ("8-K", "2026-09-30", "2026-09-30", "2.02"),
        ("8-K", "2026-12-20", "2026-12-22", "2.02"),
        ("8-K", "2026-11-30", "2026-12-01", ""),
        ("8-K12B", "2026-11-30", "2026-12-01", "2.02"),
        ("10-Q", "2026-09-30", "2026-11-10", ""),
        ("10-K", "2026-11-30", "2026-12-30", ""),
    )
    printed = report(_facts(), listed, MODEL)
    assert printed["results_filings"] == [
        {"filed": "2026-12-21", "accession": "n0"},
        {"filed": "2026-11-01", "accession": "n1"},
    ]
    assert printed["borrowing_filings"] == [{"filed": "2026-11-01", "accession": "n1"}]
