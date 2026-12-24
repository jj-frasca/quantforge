"""What a dossier page may have left out: tax, debts under other names, leaders (FINDING-417/418)."""

import json
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts.company_dossier import main

from app.research.equity.page_checks import debt_due, hidden_debts, leader_filings, tax_gap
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
        "period_end": "2025-12-31",
        "charge": 90.0,
        "paid": 30.0,
        "gap_share_of_revenue": 0.03,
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


def test_hidden_debts_take_each_tags_newest_amount_and_the_largest_tag():
    facts = _facts(
        SupplierFinanceProgramObligationCurrent=[
            _row("2024-12-31", 90e6),
            _row("2025-12-31", 60e6),
        ],
        UnrecognizedTaxBenefits=[_row("2025-12-31", 200e6)],
        LiabilityForUncertainTaxPositionsNoncurrent=[_row("2025-12-31", 120e6)],
    )
    found = hidden_debts(facts, _submissions(ANNUAL), MODEL)
    assert found["supplier_finance"] == {
        "tag": "SupplierFinanceProgramObligationCurrent",
        "period_end": "2025-12-31",
        "amount": 60.0,
        "share_of_market_value": 0.06,
    }
    assert found["disputed_tax"] is not None
    assert found["disputed_tax"]["amount"] == 200.0
    assert found["pension"] is None


def test_hidden_debts_ignore_old_and_foreign_currency_amounts():
    listed = _submissions(ANNUAL)
    old = _facts(MinorityInterest=[_row("2022-12-31", 90e6)])
    assert hidden_debts(old, listed, MODEL)["minority_interest"] is None
    euros = _facts("EUR", MinorityInterest=[_row("2025-12-31", 90e6)])
    assert hidden_debts(euros, listed, MODEL)["minority_interest"] is None


def test_a_later_filing_replaces_the_amount_for_the_same_date():
    rows = [_row("2025-12-31", 70e6, filed="2026-08-01"), _row("2025-12-31", 90e6)]
    found = hidden_debts(_facts(MinorityInterest=rows), _submissions(ANNUAL), MODEL)
    assert found["minority_interest"] is not None
    assert found["minority_interest"]["amount"] == 70.0


@given(st.floats(1e3, 1e12), st.floats(0.01, 1e4))
def test_share_of_market_value_scales_with_amount_over_price(amount, price):
    model = DossierInputs.model_validate(INPUTS | {"price": price})
    facts = _facts(MinorityInterest=[_row("2025-12-31", amount)])
    found = hidden_debts(facts, _submissions(ANNUAL), model)["minority_interest"]
    assert found is not None
    assert found["share_of_market_value"] == pytest.approx(amount / 1e6 / (price * 100))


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
        "due_within_three_years": 330.0,
        "cash_and_three_years_of_earnings": 575.0,
    }


def test_debt_due_never_counts_the_first_year_twice():
    first = ("InNextTwelveMonths", "RemainderOfFiscalYear")
    facts = _facts(**{MATURITIES + part: [_row("2025-12-31", 40e6)] for part in first})
    found = debt_due(facts, _submissions(ANNUAL), MODEL)
    assert found is not None
    assert found["due_within_three_years"] == 40.0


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
    assert set(printed) == {"tax", "hidden_debts", "debt_due", "leader_filings"}
    assert sorted(tmp_path.iterdir()) == before


def test_check_command_refuses_another_companys_filing_list(tmp_path):
    with pytest.raises(SystemExit, match="different companies"):
        main(_saved(tmp_path, cik=8))
