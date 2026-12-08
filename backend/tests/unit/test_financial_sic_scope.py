"""ADR-447: financial firms (SIC division 6) are withheld from the combined ranking."""

from pathlib import Path

from hypothesis import given
from hypothesis import strategies as st

from app.research.fundamentals.pool_guards import (
    FINANCIAL_SIC_SCOPE_FLAG,
    financial_sic_scope,
    normalized_sic,
    withhold_financial_sic_scope,
    withhold_value,
)
from app.research.fundamentals.record import FundamentalRecord, score_maps


def _record(sic: str | None, cik: int = 1) -> FundamentalRecord:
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
    )


def test_financial_sic_scope_given_division_six_codes_is_true() -> None:
    for sic in ("6022", "6798", "6311", "6199", "6500", " 6798", "6798\n"):
        assert financial_sic_scope(_record(sic))


def test_financial_sic_scope_given_other_or_unknown_codes_is_false() -> None:
    for sic in ("2834", "7372", "5999", "7011", "0100", "700", None, "", "6x", "abc", "67981"):
        assert not financial_sic_scope(_record(sic))


def test_normalized_sic_pads_strips_and_rejects_malformed() -> None:
    assert normalized_sic("700") == "0700"
    assert normalized_sic(" 6798 ") == "6798"
    for bad in (None, "", "6x", "abc", "67981", "\uff16\uff17\uff19\uff18"):
        assert normalized_sic(bad) is None


def test_withhold_financial_sic_scope_clears_value_combined_and_quality() -> None:
    (out,), n = withhold_financial_sic_scope([_record("6798")])
    assert n == 1
    assert (out.value_score, out.combined_score, out.quality_score) == (None, None, None)
    assert out.flags == ("x", FINANCIAL_SIC_SCOPE_FLAG)


def test_row_already_withheld_by_another_guard_still_gets_flag_and_loses_quality() -> None:
    (prior,), _ = withhold_value([_record("6022")], lambda r: True, "other_guard")
    (out,), n = withhold_financial_sic_scope([prior])
    assert n == 1
    assert out.quality_score is None
    assert out.flags == ("x", "other_guard", FINANCIAL_SIC_SCOPE_FLAG)


def test_guard_order_does_not_change_the_result() -> None:
    rows = [_record("6022"), _record("2834", cik=2)]
    a, _ = withhold_financial_sic_scope(withhold_value(rows, lambda r: r.cik == 1, "g")[0])
    b, _ = withhold_value(withhold_financial_sic_scope(rows)[0], lambda r: r.cik == 1, "g")
    assert [r.model_dump(exclude={"flags"}) for r in a] == [
        r.model_dump(exclude={"flags"}) for r in b
    ]
    assert [set(r.flags) for r in a] == [set(r.flags) for r in b]


def test_withhold_financial_sic_scope_leaves_non_financial_rows_identical() -> None:
    rec = _record("7372")
    assert withhold_financial_sic_scope([rec]) == ([rec], 0)


def test_withhold_financial_sic_scope_is_idempotent_and_round_trips() -> None:
    once, _ = withhold_financial_sic_scope([_record("6022"), _record("2834", cik=2)])
    twice, n = withhold_financial_sic_scope(once)
    assert n == 0 and twice == once
    assert FundamentalRecord.model_validate(once[0].model_dump(mode="json")) == once[0]


@given(st.text(alphabet="0123456789", min_size=4, max_size=4))
def test_financial_sic_scope_matches_first_digit_six(sic: str) -> None:
    assert financial_sic_scope(_record(sic)) == (sic[0] == "6")


def test_score_maps_drop_flagged_financials_from_quality_and_value() -> None:
    out, _ = withhold_financial_sic_scope([_record("6022"), _record("2834", cik=2)])
    quality, value = score_maps(out)
    assert set(quality) == set(value) == {"S2"}


def test_consolidation_applies_financial_scope_after_the_adr446_guard() -> None:
    source = (Path(__file__).parents[2] / "scripts" / "consolidate_fundamentals.py").read_text()
    after_446 = source.index("withhold_non_operating_net_income(merged)")
    assert source.index("withhold_financial_sic_scope(merged)") > after_446
