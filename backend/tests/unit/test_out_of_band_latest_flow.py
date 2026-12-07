"""ADR-439: consolidation withholds value on rows whose latest stored flow fact is not annual."""

from typing import Any

from app.data.flow_facts import AnnualFlowFacts, SelectedFlowFact, SelectedFlowFacts
from app.research.fundamentals.latest_flow_guard import (
    OUT_OF_BAND_LATEST_FLOW_FLAG,
    withhold_out_of_band_latest_flow,
)
from app.research.fundamentals.record import FundamentalRecord


def _fact(start: str | None, end: str = "2025-12-31") -> SelectedFlowFact:
    row: dict[str, Any] = {"fy": 2025, "fp": "FY", "form": "10-K", "end": end, "val": 1.0}
    if start is not None:
        row["start"] = start
    return SelectedFlowFact(tag="Revenues", unit="USD", row=row)


def _record(
    latest_start: str | None, cik: int = 1, prior_start: str = "2024-01-01"
) -> FundamentalRecord:
    history = (
        AnnualFlowFacts(
            fiscal_year=2024,
            facts=SelectedFlowFacts(revenue=_fact(prior_start, "2024-12-31")),
        ),
        AnnualFlowFacts(
            fiscal_year=2025,
            facts=SelectedFlowFacts(revenue=_fact("2025-01-01"), net_income=_fact(latest_start)),
        ),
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
        flow_fact_history=history,
    )


def test_quarter_length_latest_flow_withholds_value_and_flags() -> None:
    (out,), n = withhold_out_of_band_latest_flow([_record("2025-10-01")])
    assert n == 1
    assert (out.value_score, out.combined_score, out.quality_score) == (None, None, 0.8)
    assert out.flags == ("x", OUT_OF_BAND_LATEST_FLOW_FLAG)


def test_annual_latest_flow_is_untouched_even_with_an_old_quarter() -> None:
    rec = _record("2025-01-01", prior_start="2024-10-01")
    assert withhold_out_of_band_latest_flow([rec]) == ([rec], 0)


def test_instant_or_period_less_latest_flow_is_untouched() -> None:
    rec = _record(None)
    assert withhold_out_of_band_latest_flow([rec]) == ([rec], 0)


def test_rows_without_flow_history_are_untouched() -> None:
    rec = _record("2025-10-01").model_copy(update={"flow_fact_history": None})
    assert withhold_out_of_band_latest_flow([rec]) == ([rec], 0)


def test_guard_is_idempotent_and_round_trips() -> None:
    once, _ = withhold_out_of_band_latest_flow([_record("2025-10-01"), _record(None, cik=2)])
    twice, n = withhold_out_of_band_latest_flow(once)
    assert n == 0 and twice == once
    assert FundamentalRecord.model_validate(once[0].model_dump(mode="json")) == once[0]


def _latest_only(**facts: SelectedFlowFact) -> FundamentalRecord:
    return _record("2025-01-01").model_copy(
        update={
            "flow_fact_history": (
                AnnualFlowFacts(fiscal_year=2025, facts=SelectedFlowFacts(**facts)),
            )
        }
    )


def test_revenue_or_eps_alone_out_of_band_triggers() -> None:
    for name in ("revenue", "eps"):
        _, n = withhold_out_of_band_latest_flow([_latest_only(**{name: _fact("2025-10-01")})])
        assert n == 1


def test_unparseable_or_missing_end_triggers_like_the_parser() -> None:
    bad_start = _fact("not-a-date")
    no_end = SelectedFlowFact(
        tag="Revenues", unit="USD", row={"fy": 2025, "start": "2025-01-01", "val": 1.0}
    )
    for fact in (bad_start, no_end):
        _, n = withhold_out_of_band_latest_flow([_latest_only(revenue=fact)])
        assert n == 1


def test_round_trip_keeps_history_citation() -> None:
    from app.research.fundamentals.record import FundamentalHistoryCitation

    cited = _record("2025-10-01").model_copy(
        update={
            "history_citation": FundamentalHistoryCitation(
                symbol="S1",
                cik=1,
                entity_name="S",
                form="10-K",
                accession_number="a",
                source_url="https://www.sec.gov/",
                source="SEC EDGAR",
            )
        }
    )
    (out,), _ = withhold_out_of_band_latest_flow([cited])
    assert out.history_citation == cited.history_citation
    assert FundamentalRecord.model_validate_json(out.model_dump_json()) == out
