"""ADR-446: stored operating income and the non-operating net-income consolidation guard."""

from typing import Any

from hypothesis import given
from hypothesis import strategies as st

from app.data.flow_facts import AnnualFlowFacts, SelectedFlowFact, SelectedFlowFacts
from app.data.fundamentals import parse_company_facts_history
from app.research.fundamentals.pool_guards import (
    NON_OPERATING_NET_INCOME_FLAG,
    non_operating_net_income,
    withhold_non_operating_net_income,
)
from app.research.fundamentals.record import FundamentalRecord


def _row(val: float, fy: int = 2025, end: str = "2025-12-31") -> dict[str, Any]:
    return {
        "fy": fy,
        "fp": "FY",
        "form": "10-K",
        "filed": f"{fy + 1}-02-15",
        "accn": f"0000-{fy}",
        "start": f"{fy}-01-01",
        "end": end.replace("2025", str(fy)),
        "val": val,
    }


def _fact(tag: str, val: float, end: str = "2025-12-31") -> SelectedFlowFact:
    return SelectedFlowFact(tag=tag, unit="USD", row=_row(val, end=end))


def _record(
    revenue: float | None = 100.0,
    ni: float | None = 80.0,
    oi: float | None = -10.0,
    sic: str | None = "2834",
    oi_end: str = "2025-12-31",
    cik: int = 1,
) -> FundamentalRecord:
    facts = SelectedFlowFacts(
        revenue=_fact("Revenues", revenue) if revenue is not None else None,
        net_income=_fact("NetIncomeLoss", ni) if ni is not None else None,
        operating_income=(_fact("OperatingIncomeLoss", oi, end=oi_end) if oi is not None else None),
    )
    return FundamentalRecord(
        symbol=f"S{cik}",
        cik=cik,
        fiscal_year=2025,
        quality_score=0.8,
        value_score=0.5,
        combined_score=0.4,
        f_score=7,
        gross_profitability=0.2,
        flags=("x",),
        sic_code=sic,
        flow_fact_history=(AnnualFlowFacts(fiscal_year=2025, facts=facts),),
    )


def test_parser_stores_operating_income_in_selected_flow_facts() -> None:
    facts: dict[str, Any] = {
        "cik": 1,
        "entityName": "E",
        "facts": {
            "us-gaap": {
                "Revenues": {"units": {"USD": [_row(100.0, 2024), _row(120.0)]}},
                "NetIncomeLoss": {"units": {"USD": [_row(90.0)]}},
                "OperatingIncomeLoss": {"units": {"USD": [_row(-5.0)]}},
            }
        },
    }
    history = parse_company_facts_history(facts, "E")
    latest = history.years[-1].flow_facts
    assert latest is not None and latest.operating_income is not None
    assert latest.operating_income.tag == "OperatingIncomeLoss"
    assert latest.operating_income.row["val"] == -5.0
    quarter = {**_row(-1.0), "start": "2025-10-01"}
    facts["facts"]["us-gaap"]["OperatingIncomeLoss"]["units"]["USD"] = [quarter]
    quarterly = parse_company_facts_history(facts, "E").years[-1].flow_facts
    assert quarterly is not None and quarterly.operating_income is None
    prior = history.years[0].flow_facts
    assert prior is not None and prior.operating_income is None
    assert "operating_income" not in prior.model_dump(mode="json")


def test_negative_operating_income_with_high_ni_is_withheld_and_flagged() -> None:
    (out,), n = withhold_non_operating_net_income([_record()])
    assert n == 1
    assert (out.value_score, out.combined_score, out.quality_score) == (None, None, 0.8)
    assert out.flags == ("x", NON_OPERATING_NET_INCOME_FLAG)


def test_positive_but_small_operating_income_is_flagged() -> None:
    assert non_operating_net_income(_record(ni=80.0, oi=50.0))


def test_operating_margin_class_is_untouched() -> None:
    assert not non_operating_net_income(_record(ni=80.0, oi=60.0))


def test_boundary_at_exactly_one_and_a_half_times_oi_is_untouched() -> None:
    assert not non_operating_net_income(_record(ni=75.0, oi=50.0))


def test_ni_at_or_below_half_of_revenue_is_untouched() -> None:
    assert not non_operating_net_income(_record(ni=50.0, oi=-10.0))


def test_sic_six_and_unknown_sic_are_untouched() -> None:
    assert not non_operating_net_income(_record(sic="6798"))
    assert not non_operating_net_income(_record(sic=None))


def test_ni_exactly_half_of_revenue_is_untouched_and_zero_oi_is_flagged() -> None:
    assert not non_operating_net_income(_record(ni=50.0, oi=0.0))
    assert non_operating_net_income(_record(ni=51.0, oi=0.0))


def test_non_numeric_or_bool_values_are_untouched() -> None:
    rec = _record()
    history = rec.flow_fact_history
    assert history is not None and history[-1].facts is not None
    oi = history[-1].facts.operating_income
    assert oi is not None
    for bad in (True, "12", None):
        facts = history[-1].facts.model_copy(
            update={"operating_income": oi.model_copy(update={"row": {**oi.row, "val": bad}})}
        )
        broken = rec.model_copy(
            update={"flow_fact_history": (AnnualFlowFacts(fiscal_year=2025, facts=facts),)}
        )
        assert not non_operating_net_income(broken)


def test_reads_latest_year_only_without_fallback() -> None:
    rec = _record()
    history = rec.flow_fact_history
    assert history is not None
    shifted = rec.model_copy(
        update={"flow_fact_history": (history[0], AnnualFlowFacts(fiscal_year=2026, facts=None))}
    )
    assert not non_operating_net_income(shifted)


def test_flagged_row_with_restored_value_is_cleared_again() -> None:
    (once,), _ = withhold_non_operating_net_income([_record()])
    restored = once.model_copy(update={"value_score": 0.5, "combined_score": 0.4})
    (out,), n = withhold_non_operating_net_income([restored])
    assert (
        n == 1 and out.value_score is None and out.flags.count(NON_OPERATING_NET_INCOME_FLAG) == 1
    )


def test_missing_operating_income_ni_or_revenue_is_untouched() -> None:
    assert not non_operating_net_income(_record(oi=None))
    assert not non_operating_net_income(_record(ni=None))
    assert not non_operating_net_income(_record(revenue=None))


def test_non_positive_revenue_is_untouched() -> None:
    assert not non_operating_net_income(_record(revenue=0.0))
    assert not non_operating_net_income(_record(revenue=-100.0, ni=-80.0))


def test_period_mismatch_is_untouched() -> None:
    assert not non_operating_net_income(_record(oi_end="2025-09-30"))


def test_rows_without_flow_history_are_untouched() -> None:
    rec = _record().model_copy(update={"flow_fact_history": None})
    assert withhold_non_operating_net_income([rec]) == ([rec], 0)


def test_guard_is_idempotent_and_round_trips() -> None:
    once, _ = withhold_non_operating_net_income([_record(), _record(oi=60.0, cik=2)])
    twice, n = withhold_non_operating_net_income(once)
    assert n == 0 and twice == once
    assert FundamentalRecord.model_validate(once[0].model_dump(mode="json")) == once[0]


@given(
    revenue=st.floats(min_value=1e3, max_value=1e12),
    ni_share=st.floats(min_value=0.0, max_value=5.0),
    oi_share=st.floats(min_value=-5.0, max_value=5.0),
)
def test_flag_implies_the_measured_class(revenue: float, ni_share: float, oi_share: float) -> None:
    ni, oi = revenue * ni_share, revenue * oi_share
    if non_operating_net_income(_record(revenue=revenue, ni=ni, oi=oi)):
        assert ni / revenue > 0.5
        assert ni > 1.5 * max(oi, 0.0)
