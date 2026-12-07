"""ADR-029 Layer 3: the FundamentalRecord contract + pure compute/merge/leaderboard for the
fundamental discovery sweep. A record is a per-company score snapshot; merge dedups by CIK using
the higher fiscal-year label and incoming ties (bounding the pool to one row per company); the leaderboard
ranks the "genuinely good, reasonably priced" companies. All pure — the network lives in the script."""

import json
import math
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
from app.research.fundamentals.record import (
    FundamentalRecord,
    compute_fundamental_record,
    load_fundamentals_pool,
    load_fundamentals_shard,
    merge_fundamental_records,
    rank_fundamentals,
    score_maps,
)


def _year(fy: int, **overrides: float | None) -> AnnualFundamentals:
    base: dict[str, float | None] = {
        "fiscal_year": fy,
        "revenue": 1000.0,
        "net_income": 100.0,
        "shares_diluted": 50.0,
        "total_assets": 2000.0,
        "total_current_assets": 800.0,
        "total_current_liabilities": 400.0,
        "long_term_debt": 500.0,
        "gross_profit": 400.0,
        "operating_cash_flow": 150.0,
        "retained_earnings": 300.0,
        "total_equity": 1200.0,
    }
    base.update(overrides)
    return AnnualFundamentals(**base)  # type: ignore[arg-type]


def _history(
    symbol: str = "TEST", cik: int = 320193, *years: AnnualFundamentals
) -> FundamentalsHistory:
    return FundamentalsHistory(
        symbol=symbol,
        cik=cik,
        entity_name="Test Corp",
        form="10-K",
        accession_number="0000000000-00-000000",
        source_url="https://www.sec.gov/",
        years=tuple(years),
    )


def _record(
    symbol: str,
    cik: int,
    fy: int,
    *,
    quality: float | None = 0.5,
    value: float | None = None,
    combined: float | None = None,
) -> FundamentalRecord:
    if combined is not None and value is None:
        quality = combined
        value = 1.0
    elif combined is None and quality is not None and value is not None:
        combined = quality * value
    return FundamentalRecord(
        symbol=symbol,
        cik=cik,
        fiscal_year=fy,
        quality_score=quality,
        value_score=value,
        combined_score=combined,
        f_score=5,
        gross_profitability=0.2,
    )


# ---- compute_fundamental_record ------------------------------------------------------------------


def test_compute_without_price_yields_quality_only() -> None:
    hist = _history("AAA", 1, _year(2023), _year(2024))
    rec = compute_fundamental_record(hist)
    assert rec.symbol == "AAA" and rec.cik == 1 and rec.fiscal_year == 2024
    assert rec.quality_score is not None
    assert rec.value_score is None  # no price -> no valuation leg
    assert rec.combined_score is None
    assert rec.f_score >= 1


def test_compute_with_price_adds_value_and_combined() -> None:
    hist = _history("BBB", 2, _year(2023), _year(2024))
    rec = compute_fundamental_record(hist, price=10.0)
    assert rec.quality_score is not None
    # value may or may not be computable from these inputs, but combined is defined iff both exist.
    if rec.value_score is not None:
        assert rec.combined_score == rec.quality_score * rec.value_score
    else:
        assert rec.combined_score is None


def test_compute_with_full_price_history_populates_pe_ps_percentiles() -> None:
    # FINDING-052/ADR-124: compute_fundamental_record's own-history P/E and P/S percentile legs
    # (ADR-022) need each YEAR's `price` populated (via price_join.attach_fiscal_year_prices), not
    # just the current price — a history whose years all lack `price` can never produce a
    # percentile (multiples.py's pe_hist/ps_hist filter on `y.price is not None`), which is exactly
    # what fundamental_sweep.py was doing in production before this fix.
    hist = _history(
        "CCC",
        3,
        _year(2021, eps=1.0, price=8.0),
        _year(2022, eps=1.2, price=10.0),
        _year(2023, eps=1.5, price=15.0),
    )
    rec = compute_fundamental_record(hist, price=20.0)
    assert rec.value_score is not None
    assert rec.combined_score == rec.quality_score * rec.value_score
    assert not any("insufficient P/E history" in f for f in rec.flags)
    assert not any("insufficient P/S history" in f for f in rec.flags)


def test_compute_empty_history_is_all_none_but_records_identity() -> None:
    hist = _history("EMPTY", 9)
    rec = compute_fundamental_record(hist)
    assert rec.symbol == "EMPTY" and rec.cik == 9
    assert rec.quality_score is None and rec.combined_score is None
    assert "no fundamentals history" in rec.flags


def test_compute_defaults_sic_description_to_none() -> None:
    hist = _history("AAA", 1, _year(2023))
    assert compute_fundamental_record(hist).sic_description is None


def test_compute_attaches_the_given_sic_description() -> None:
    hist = _history("AAA", 1, _year(2023))
    rec = compute_fundamental_record(hist, sic_description="Electronic Computers")
    assert rec.sic_description == "Electronic Computers"


def test_compute_defaults_sic_code_to_none() -> None:
    hist = _history("AAA", 1, _year(2023))
    assert compute_fundamental_record(hist).sic_code is None


def test_compute_attaches_the_given_sic_code_independently_of_description() -> None:
    """ADR-146: the two fields travel together but are set independently -- a caller passing only
    the code (or only the description) must not accidentally clobber the other."""
    hist = _history("AAA", 1, _year(2023))
    rec = compute_fundamental_record(hist, sic_code="3571")
    assert rec.sic_code == "3571"
    assert rec.sic_description is None


def test_record_defensively_freezes_flags_and_preserves_json_shape() -> None:
    flags = ["source warning"]
    record = FundamentalRecord(
        symbol="AAA",
        cik=1,
        fiscal_year=2024,
        quality_score=0.5,
        value_score=0.4,
        combined_score=0.2,
        f_score=5,
        gross_profitability=0.2,
        flags=flags,
    )

    flags.append("caller mutation")
    assert record.flags == ("source warning",)
    with pytest.raises(AttributeError):
        record.flags.append("public mutation")  # type: ignore[attr-defined]
    assert record.model_dump(mode="json")["flags"] == ["source warning"]
    assert FundamentalRecord.model_validate_json(record.model_dump_json()) == record


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("quality_score", math.nan),
        ("value_score", math.inf),
        ("combined_score", -math.inf),
        ("gross_profitability", math.nan),
        ("quality_score", -0.01),
        ("value_score", 1.01),
        ("combined_score", 1.01),
        ("f_score", -1),
        ("f_score", 10),
    ],
)
def test_record_rejects_invalid_score_values(field: str, value: float) -> None:
    payload = _record("AAA", 1, 2024).model_dump(round_trip=True)
    payload[field] = value
    with pytest.raises(ValidationError):
        FundamentalRecord.model_validate(payload)


@pytest.mark.parametrize(
    ("quality", "value", "combined"),
    [
        (0.5, 0.4, 0.3),
        (0.5, 0.4, None),
        (None, 0.4, 0.0),
        (0.5, None, 0.0),
    ],
)
def test_record_rejects_incoherent_combined_score(
    quality: float | None, value: float | None, combined: float | None
) -> None:
    with pytest.raises(ValidationError):
        FundamentalRecord(
            symbol="AAA",
            cik=1,
            fiscal_year=2024,
            quality_score=quality,
            value_score=value,
            combined_score=combined,
            f_score=5,
            gross_profitability=0.2,
        )


# ---- merge_fundamental_records -------------------------------------------------------------------


def test_merge_dedups_by_cik_keeping_newest_filing() -> None:
    old = _record("AAA", 1, 2022)
    new = _record("AAA", 1, 2024)
    merged = merge_fundamental_records([old], [new])
    assert len(merged) == 1 and merged[0].fiscal_year == 2024


def test_merge_keeps_existing_when_incoming_is_older() -> None:
    existing = _record("AAA", 1, 2024)
    stale = _record("AAA", 1, 2020)
    merged = merge_fundamental_records([existing], [stale])
    assert merged[0].fiscal_year == 2024  # never regress to an older filing


def test_merge_incoming_wins_on_equal_fiscal_year() -> None:
    old = _record("AAA", 1, 2024, quality=0.1)
    fresh = _record("AAA", 1, 2024, quality=0.9)
    merged = merge_fundamental_records([old], [fresh])
    assert merged[0].quality_score == 0.9  # idempotent re-run refreshes in place


def test_merge_primary_ticker_replaces_secondary_security_row_same_cik() -> None:
    # ADR-434: once the sweep walks primary tickers, BAC replaces the BAC-PO row in place.
    merged = merge_fundamental_records(
        [_record("BAC-PO", 70858, 2025)], [_record("BAC", 70858, 2025)]
    )
    assert [r.symbol for r in merged] == ["BAC"]


def test_merge_unions_distinct_ciks() -> None:
    merged = merge_fundamental_records([_record("AAA", 1, 2024)], [_record("BBB", 2, 2024)])
    assert {r.cik for r in merged} == {1, 2}


@pytest.mark.parametrize("side", ["existing", "incoming"])
def test_merge_revalidates_unchecked_record_copies(side: str) -> None:
    valid = _record("AAA", 1, 2024, quality=0.5, value=0.4, combined=0.2)
    unchecked = valid.model_copy(update={"combined_score": 0.9})

    with pytest.raises(ValidationError):
        merge_fundamental_records(
            [unchecked] if side == "existing" else [],
            [unchecked] if side == "incoming" else [],
        )


# ---- rank_fundamentals (leaderboard) -------------------------------------------------------------


def test_rank_by_combined_orders_desc_and_drops_none() -> None:
    records = [
        _record("LOW", 1, 2024, combined=0.1),
        _record("HIGH", 2, 2024, combined=0.9),
        _record("MID", 3, 2024, combined=0.5),
        _record("NONE", 4, 2024, combined=None),
    ]
    ranked = rank_fundamentals(records, by="combined")
    assert [r.symbol for r in ranked] == ["HIGH", "MID", "LOW"]  # NONE excluded


def test_rank_by_quality_respects_top_n() -> None:
    records = [_record(f"S{i}", i, 2024, quality=i / 10.0) for i in range(1, 6)]
    ranked = rank_fundamentals(records, by="quality", top=2)
    assert [r.symbol for r in ranked] == ["S5", "S4"]


def test_rank_empty_when_all_scores_none() -> None:
    records = [_record("A", 1, 2024, quality=None, combined=None)]
    assert rank_fundamentals(records, by="quality") == []


# ---- score_maps (pool -> cross-sectional score inputs, ADR-029 4b) --------------------------------


def test_score_maps_projects_quality_and_value_by_symbol() -> None:
    records = [
        _record("AAA", 1, 2024, quality=0.8, value=0.3),
        _record("BBB", 2, 2024, quality=0.4, value=0.9),
    ]
    quality, value = score_maps(records)
    assert quality == {"AAA": 0.8, "BBB": 0.4}
    assert value == {"AAA": 0.3, "BBB": 0.9}


def test_score_maps_omits_symbols_whose_leg_is_unscored() -> None:
    # A name with no meaningful valuation (non-positive EPS, no P/S history) has value_score=None.
    # It must be ABSENT from the value map — never coerced to 0.0, which would rank it as the most
    # expensive name in the universe and put it in the short leg on missing data.
    records = [_record("HASQ", 1, 2024, quality=0.7, value=None)]
    quality, value = score_maps(records)
    assert quality == {"HASQ": 0.7}
    assert value == {}


# ---- load_fundamentals_pool ----------------------------------------------------------------------


def test_load_fundamentals_pool_round_trips_records(tmp_path: Path) -> None:
    path = tmp_path / "fundamentals_pool.json"
    records = [_record("AAA", 1, 2024, quality=0.8, value=0.3)]
    path.write_text(json.dumps([r.model_dump(mode="json") for r in records]))
    assert load_fundamentals_pool(path) == records


def test_load_fundamentals_pool_is_empty_when_the_file_is_absent(tmp_path: Path) -> None:
    # The pool is written only by the cloud sweep (ADR-030), so a fresh clone has no file yet —
    # readers must degrade to "no scores" rather than crash the hunt.
    assert load_fundamentals_pool(tmp_path / "missing.json") == []


def test_load_fundamentals_shard_returns_records_for_a_good_shard(tmp_path: Path) -> None:
    path = tmp_path / "fundamentals_shard_0.json"
    records = [_record("AAA", 1, 2024, quality=0.8, value=0.3)]
    path.write_text(json.dumps([r.model_dump(mode="json") for r in records]))
    assert load_fundamentals_shard(path) == records


def test_load_fundamentals_shard_returns_none_for_truncated_json(tmp_path: Path) -> None:
    # FINDING-057/ADR-129: a shard writer killed mid-write (a 350-minute-timeout cloud job) can
    # leave truncated/invalid JSON. consolidate_fundamentals.py folds every shard's output into
    # ONE pool file in one loop — a single corrupt shard must not cost every OTHER shard's work
    # for the week, mirroring the "a bad name never crashes the shard" resilience already
    # established in fundamental_sweep.py itself.
    path = tmp_path / "fundamentals_shard_1.json"
    path.write_text('[{"symbol": "AAA", "cik": 1,')  # truncated
    assert load_fundamentals_shard(path) is None


def test_load_fundamentals_shard_returns_none_for_invalid_records(tmp_path: Path) -> None:
    path = tmp_path / "fundamentals_shard_2.json"
    path.write_text(json.dumps([{"not": "a valid FundamentalRecord"}]))
    assert load_fundamentals_shard(path) is None
