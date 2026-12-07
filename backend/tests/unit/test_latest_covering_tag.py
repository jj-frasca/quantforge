"""ADR-438: the fallback tag with the latest admitted fiscal year supplies the whole series."""

from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.fundamentals import _annual_facts, parse_company_facts_history

RFCWC = "RevenueFromContractWithCustomerExcludingAssessedTax"
TAGS = (RFCWC, "Revenues", "SalesRevenueNet")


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


def _q4(fy: int, val: float) -> dict[str, Any]:
    return dict(_annual(fy, val), start=f"{fy}-10-01")


def _gaap(**series: list[dict[str, Any]]) -> dict[str, Any]:
    return {tag: {"units": {"USD": rows}} for tag, rows in series.items()}


def test_first_tag_frozen_by_quarters_yields_to_a_current_tag() -> None:
    gaap = {
        **_gaap(**{RFCWC: [_annual(2017, 10.0), _annual(2018, 11.0), _q4(2023, 3.0)]}),
        **_gaap(Revenues=[_annual(2022, 50.0), _annual(2023, 60.0)]),
    }
    rows = _annual_facts(gaap, TAGS)
    assert [(r["fy"], r["val"]) for r in rows] == [(2022, 50.0), (2023, 60.0)]


def test_current_first_tag_is_kept_on_a_tie() -> None:
    gaap = {
        **_gaap(**{RFCWC: [_annual(2023, 10.0)]}),
        **_gaap(Revenues=[_annual(2022, 50.0), _annual(2023, 60.0)]),
    }
    assert [r["val"] for r in _annual_facts(gaap, TAGS)] == [10.0]


def test_series_never_mixes_tags() -> None:
    gaap = {
        **_gaap(**{RFCWC: [_annual(2015, 1.0), _annual(2016, 2.0)]}),
        **_gaap(Revenues=[_annual(2020, 50.0)]),
    }
    assert [r["fy"] for r in _annual_facts(gaap, TAGS)] == [2020]


def test_history_flow_attribution_names_the_chosen_tag() -> None:
    facts = {
        "cik": 1,
        "entityName": "GE-like",
        "facts": {
            "us-gaap": {
                RFCWC: {"units": {"USD": [_annual(2018, 11.0), _q4(2023, 3.0)]}},
                "Revenues": {"units": {"USD": [_annual(2022, 50.0), _annual(2023, 60.0)]}},
            }
        },
    }
    history = parse_company_facts_history(facts, "GEL")
    assert [y.fiscal_year for y in history.years] == [2022, 2023]
    assert history.years[-1].revenue == 60.0
    flows = history.years[-1].flow_facts
    assert flows is not None and flows.revenue is not None
    assert flows.revenue.tag == "Revenues"


@given(
    st.lists(st.integers(2010, 2026), max_size=5),
    st.lists(st.integers(2010, 2026), max_size=5),
)
def test_chosen_series_has_the_latest_year_and_one_tag(a: list[int], b: list[int]) -> None:
    gaap = {
        **_gaap(**{RFCWC: [_annual(fy, 1.0) for fy in a]}),
        **_gaap(Revenues=[_annual(fy, 2.0) for fy in b]),
    }
    rows = _annual_facts(gaap, TAGS)
    if not a and not b:
        assert rows == []
        return
    assert max(r["fy"] for r in rows) == max(a + b)
    assert len({r["val"] for r in rows}) == 1
    if a and max(a) >= max(b, default=0):
        assert rows[0]["val"] == 1.0


def test_later_tag_with_only_a_newer_quarter_does_not_win() -> None:
    gaap = {
        **_gaap(**{RFCWC: [_annual(2022, 10.0), _annual(2023, 11.0)]}),
        **_gaap(Revenues=[_annual(2022, 50.0), _q4(2025, 3.0)]),
    }
    assert [r["val"] for r in _annual_facts(gaap, TAGS)] == [10.0, 11.0]


def test_third_tag_can_win() -> None:
    gaap = {
        **_gaap(**{RFCWC: [_annual(2016, 1.0)]}),
        **_gaap(Revenues=[_annual(2019, 2.0)]),
        **_gaap(SalesRevenueNet=[_annual(2024, 3.0)]),
    }
    assert [r["val"] for r in _annual_facts(gaap, TAGS)] == [3.0]


def test_eps_falls_back_to_basic_when_diluted_is_stale() -> None:
    def eps(fy: int, v: float) -> dict[str, Any]:
        return _annual(fy, v)

    gaap = {
        "EarningsPerShareDiluted": {"units": {"USD/shares": [eps(2018, 1.0)]}},
        "EarningsPerShareBasic": {"units": {"USD/shares": [eps(2024, 2.0), eps(2025, 2.5)]}},
    }
    rows = _annual_facts(
        gaap, ("EarningsPerShareDiluted", "EarningsPerShareBasic"), unit="USD/shares"
    )
    assert [(r["fy"], r["val"]) for r in rows] == [(2024, 2.0), (2025, 2.5)]


def test_instant_concept_chooses_the_current_tag() -> None:
    def inst(fy: int, v: float) -> dict[str, Any]:
        row = _annual(fy, v)
        del row["start"]
        return row

    gaap = _gaap(
        LongTermDebtNoncurrent=[inst(2017, 5.0)],
        LongTermDebt=[inst(2024, 7.0), inst(2025, 8.0)],
    )
    rows = _annual_facts(gaap, ("LongTermDebtNoncurrent", "LongTermDebt"))
    assert [r["val"] for r in rows] == [7.0, 8.0]


def test_snapshot_reflects_the_switched_tag() -> None:
    from app.data.fundamentals import parse_company_facts

    facts = {
        "cik": 1,
        "entityName": "GE-like",
        "facts": {
            "us-gaap": {
                RFCWC: {"units": {"USD": [_annual(2018, 11.0), _q4(2023, 3.0)]}},
                "Revenues": {"units": {"USD": [_annual(2022, 50.0), _annual(2023, 60.0)]}},
            }
        },
    }
    snap = parse_company_facts(facts, "GEL")
    assert (snap.fiscal_year, snap.revenue) == (2023, 60.0)
    assert snap.revenue_growth_yoy == pytest.approx(0.2)
