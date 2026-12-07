"""ADR-436: the sweep withholds the value score when the latest fiscal year is stale."""

import importlib
import json
from datetime import date
from pathlib import Path

from hypothesis import given
from hypothesis import strategies as st

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
from app.research.fundamentals.record import (
    FundamentalRecord,
    load_fundamentals_shard,
    merge_fundamental_records,
)
from app.research.fundamentals.staleness import (
    STALE_FISCAL_YEAR_FLAG,
    is_stale_fiscal_year,
    withhold_stale_value,
)

sweep = importlib.import_module("scripts.fundamental_sweep")


def _year(fy: int) -> AnnualFundamentals:
    return AnnualFundamentals(
        fiscal_year=fy,
        revenue=1000.0 + fy,
        net_income=100.0,
        eps=2.0,
        shares_diluted=50.0,
        total_assets=2000.0,
        total_current_assets=800.0,
        total_current_liabilities=400.0,
        long_term_debt=500.0,
        gross_profit=400.0,
        operating_cash_flow=150.0,
        retained_earnings=300.0,
        total_equity=1200.0,
        price=30.0,
    )


def _history(*fys: int) -> FundamentalsHistory:
    return FundamentalsHistory(
        symbol="OLD",
        cik=1,
        entity_name="Old Corp",
        form="10-K",
        accession_number="0000000000-00-000000",
        source_url="https://www.sec.gov/",
        years=tuple(_year(fy) for fy in fys),
    )


def test_three_years_behind_is_stale() -> None:
    assert is_stale_fiscal_year(2023, date(2026, 12, 7))
    assert is_stale_fiscal_year(2010, date(2026, 1, 1))


def test_timely_labels_are_not_stale_even_in_january() -> None:
    assert not is_stale_fiscal_year(2024, date(2026, 12, 31))
    assert not is_stale_fiscal_year(2025, date(2027, 1, 2))
    assert not is_stale_fiscal_year(2026, date(2026, 6, 30))


@given(st.integers(1990, 2100), st.dates(date(1995, 1, 1), date(2100, 12, 31)))
def test_stale_iff_three_or_more_years_behind(fy: int, as_of: date) -> None:
    assert is_stale_fiscal_year(fy, as_of) == (as_of.year - fy >= 3)


def test_sweep_withholds_value_and_flags_a_stale_record() -> None:
    record = sweep._score_record(
        _history(2020, 2021, 2022, 2023), 30.0, None, None, date(2026, 12, 7)
    )
    assert record.fiscal_year == 2023
    assert record.value_score is None
    assert record.combined_score is None
    assert record.quality_score is not None
    assert STALE_FISCAL_YEAR_FLAG in record.flags


def test_sweep_keeps_value_for_a_current_record() -> None:
    record = sweep._score_record(
        _history(2022, 2023, 2024, 2025), 30.0, "x", "1000", date(2026, 12, 7)
    )
    assert record.value_score is not None
    assert STALE_FISCAL_YEAR_FLAG not in record.flags
    assert (record.sic_description, record.sic_code) == ("x", "1000")


def test_stale_flag_is_recorded_even_without_a_price() -> None:
    record = sweep._score_record(_history(2017), None, None, None, date(2026, 12, 7))
    assert record.value_score is None
    assert STALE_FISCAL_YEAR_FLAG in record.flags


def _scored(fy: int) -> FundamentalRecord:
    return FundamentalRecord(
        symbol="OLD",
        cik=1,
        fiscal_year=fy,
        quality_score=0.8,
        value_score=0.5,
        combined_score=0.4,
        f_score=7,
        gross_profitability=0.2,
        flags=("x",),
    )


def test_score_record_boundary_is_year_minus_three() -> None:
    as_of = date(2026, 12, 7)
    fresh = sweep._score_record(_history(2021, 2022, 2023, 2024), 30.0, None, None, as_of)
    stale = sweep._score_record(_history(2020, 2021, 2022, 2023), 30.0, None, None, as_of)
    assert STALE_FISCAL_YEAR_FLAG not in fresh.flags
    assert STALE_FISCAL_YEAR_FLAG in stale.flags


def test_score_record_on_empty_history_is_not_flagged() -> None:
    record = sweep._score_record(_history(), None, None, None, date(2026, 12, 7))
    assert record.quality_score is None
    assert STALE_FISCAL_YEAR_FLAG not in record.flags


def test_stale_record_survives_a_json_round_trip(tmp_path: Path) -> None:
    record = sweep._score_record(_history(2019, 2020), 30.0, None, None, date(2026, 12, 7))
    shard = tmp_path / "fundamentals_shard_0.json"
    shard.write_text(json.dumps([record.model_dump(mode="json")]))
    loaded = load_fundamentals_shard(shard)
    assert loaded == [record]


def test_stale_incoming_row_replaces_a_scored_row_of_the_same_year() -> None:
    incoming = sweep._score_record(_history(2022, 2023), 30.0, None, None, date(2026, 12, 7))
    (merged,) = merge_fundamental_records([_scored(2023)], [incoming])
    assert merged.combined_score is None
    assert STALE_FISCAL_YEAR_FLAG in merged.flags


def test_withhold_clears_value_on_rows_that_aged_past_the_threshold() -> None:
    rows = [_scored(2023), _scored(2024).model_copy(update={"cik": 2})]
    out, n = withhold_stale_value(rows, date(2026, 12, 7))
    assert n == 1
    assert (out[0].value_score, out[0].combined_score) == (None, None)
    assert out[0].quality_score == 0.8
    assert out[0].flags == ("x", STALE_FISCAL_YEAR_FLAG)
    assert out[1] == rows[1]


def test_withhold_is_idempotent_and_keeps_validation() -> None:
    once, _ = withhold_stale_value([_scored(2020)], date(2026, 12, 7))
    twice, n = withhold_stale_value(once, date(2026, 12, 7))
    assert n == 0
    assert twice == once
    assert FundamentalRecord.model_validate(twice[0].model_dump(mode="json")) == twice[0]
