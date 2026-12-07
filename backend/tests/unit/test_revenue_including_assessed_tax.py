"""ADR-440: revenue including assessed tax is a fallback total-revenue tag (FINDING-364)."""

from typing import Any

from app.data.fundamentals import _REVENUE_TAGS, parse_company_facts_history

INCLUDING = "RevenueFromContractWithCustomerIncludingAssessedTax"
EXCLUDING = "RevenueFromContractWithCustomerExcludingAssessedTax"


def _annual(fy: int, val: float) -> dict[str, Any]:
    return {
        "fy": fy,
        "fp": "FY",
        "form": "10-K",
        "start": f"{fy}-01-01",
        "end": f"{fy}-12-31",
        "val": val,
        "accn": f"a{fy}",
        "filed": f"{fy + 1}-02-01",
    }


def _facts(**series: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "cik": 1,
        "entityName": "Excise Corp",
        "facts": {"us-gaap": {t: {"units": {"USD": rows}} for t, rows in series.items()}},
    }


def test_including_tag_is_listed_last_so_listed_tags_win_ties() -> None:
    assert _REVENUE_TAGS[-1] == INCLUDING
    assert _REVENUE_TAGS[0] == EXCLUDING


def test_stale_excluding_series_yields_to_a_current_including_series() -> None:
    facts = _facts(
        **{
            EXCLUDING: [_annual(2017, 10.0)],
            INCLUDING: [_annual(2024, 120.0), _annual(2025, 130.0)],
        }
    )
    history = parse_company_facts_history(facts, "EXC")
    assert [(y.fiscal_year, y.revenue) for y in history.years] == [(2024, 120.0), (2025, 130.0)]
    flows = history.years[-1].flow_facts
    assert flows is not None and flows.revenue is not None
    assert flows.revenue.tag == INCLUDING


def test_current_excluding_series_is_kept_over_including_on_a_tie() -> None:
    facts = _facts(**{EXCLUDING: [_annual(2025, 100.0)], INCLUDING: [_annual(2025, 110.0)]})
    assert parse_company_facts_history(facts, "EXC").years[-1].revenue == 100.0


def test_including_only_filer_now_parses() -> None:
    facts = _facts(**{INCLUDING: [_annual(2025, 7.0)]})
    assert parse_company_facts_history(facts, "INC").years[-1].revenue == 7.0
