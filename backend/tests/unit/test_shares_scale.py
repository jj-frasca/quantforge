"""Corroborated diluted-shares scale repair (ADR-432, FINDING-360). Fixture-based, no network."""

import math
from typing import Any

from hypothesis import given
from hypothesis import strategies as st

from app.data.fundamentals import parse_company_facts_history
from app.data.shares_scale import ShareYear, cover_shares_by_accn, scale_repairs, scale_suspect
from app.research.fundamentals.quality import piotroski_f_score
from app.research.valuation.multiples import identity_gross

NI = 100_000_000.0
EPS = 2.0
SHARES = 50_000_000.0


def _ok(fy_shares: float = SHARES, cover: float | None = SHARES) -> ShareYear:
    return ShareYear(eps=EPS, shares=fy_shares, net_income=NI, cover=cover)


def test_shares_in_thousands_with_corroborating_cover_is_repaired() -> None:
    assert scale_repairs({2023: _ok(SHARES / 1_000)}) == {2023: -1}


def test_over_scaled_shares_repaired_with_positive_k() -> None:
    assert scale_repairs({2023: _ok(SHARES * 1_000)}) == {2023: 1}


def test_k_minus_two_repaired() -> None:
    assert scale_repairs({2023: _ok(SHARES / 1_000_000)}) == {2023: -2}


def test_consistent_year_never_repaired() -> None:
    assert scale_repairs({2023: _ok()}) == {}


def test_no_cover_means_no_repair() -> None:
    assert scale_repairs({2023: _ok(SHARES / 1_000, cover=None)}) == {}


def test_net_income_broken_not_repaired() -> None:
    # Shares agree with cover; NI is 10^3 too small -> identity says k=1 but cover rejects.
    year = ShareYear(eps=EPS, shares=SHARES, net_income=NI / 1_000, cover=SHARES)
    assert scale_repairs({2023: year}) == {}


def test_cover_also_in_thousands_not_repaired() -> None:
    assert scale_repairs({2023: _ok(SHARES / 1_000, cover=SHARES / 1_000)}) == {}


def test_small_net_income_not_checkable() -> None:
    year = ShareYear(eps=0.01, shares=50.0, net_income=500_000.0, cover=50_000.0)
    assert scale_repairs({2023: year}) == {}


def test_missing_or_zero_operand_not_repaired() -> None:
    assert scale_repairs({2023: ShareYear(eps=None, shares=1.0, net_income=NI, cover=1.0)}) == {}
    assert scale_repairs({2023: ShareYear(eps=0.0, shares=1.0, net_income=NI, cover=1.0)}) == {}
    assert (
        scale_repairs({2023: ShareYear(eps=EPS, shares=1.0, net_income=math.nan, cover=1.0)}) == {}
    )


def test_non_scale_gross_not_repaired() -> None:
    assert scale_repairs({2023: _ok(SHARES / 30)}) == {}


def test_contradicting_consistent_neighbour_blocks_repair() -> None:
    # Neighbour's shares are 10x the repaired value (e.g. a reverse split between them).
    neighbour = ShareYear(eps=EPS / 10, shares=SHARES * 10, net_income=NI, cover=SHARES * 10)
    years = {2022: neighbour, 2023: _ok(SHARES / 1_000)}
    assert scale_repairs(years) == {}


def test_agreeing_neighbour_allows_repair() -> None:
    years = {2022: _ok(), 2023: _ok(SHARES / 1_000), 2024: _ok()}
    assert scale_repairs(years) == {2023: -1}


def test_one_agreeing_neighbour_is_enough() -> None:
    contra = ShareYear(eps=EPS / 10, shares=SHARES * 10, net_income=NI, cover=SHARES * 10)
    years = {2022: contra, 2023: _ok(SHARES / 1_000), 2024: _ok()}
    assert scale_repairs(years) == {2023: -1}


def test_scale_neighbour_does_not_count_as_consistent() -> None:
    years = {2022: _ok(SHARES / 1_000), 2023: _ok(SHARES / 1_000)}
    assert scale_repairs(years) == {2022: -1, 2023: -1}


def _dei(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {"facts": {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": rows}}}}}


def test_cover_by_accn_single_value() -> None:
    facts = _dei([{"accn": "a", "val": 5.0}, {"accn": "a", "val": 5.0}, {"accn": "b", "val": 7}])
    assert cover_shares_by_accn(facts) == {"a": 5.0, "b": 7.0}


def test_cover_by_accn_drops_multi_value_and_nonpositive() -> None:
    facts = _dei([{"accn": "a", "val": 5.0}, {"accn": "a", "val": 6.0}, {"accn": "b", "val": 0}])
    assert cover_shares_by_accn(facts) == {}


def test_cover_by_accn_missing_dei() -> None:
    assert cover_shares_by_accn({"facts": {}}) == {}
    assert cover_shares_by_accn({}) == {}


@given(
    k=st.sampled_from([-2, -1, 1, 2]),
    shares=st.floats(min_value=1e7, max_value=1e10),
    eps=st.floats(min_value=0.5, max_value=50.0),
    cover_ratio=st.floats(min_value=0.6, max_value=1.6),
)
def test_property_corroborated_repair_restores_identity(
    k: int, shares: float, eps: float, cover_ratio: float
) -> None:
    ni = eps * shares
    year = ShareYear(
        eps=eps, shares=shares * 10 ** (3 * k), net_income=ni, cover=shares * cover_ratio
    )
    repairs = scale_repairs({2020: year})
    assert repairs == {2020: k}
    repaired = year.shares * 10 ** (-3 * repairs[2020])
    assert math.isclose(eps * repaired / ni, 1.0, rel_tol=1e-9)


# --- integration through parse_company_facts_history ---


def _row(val: float, fy: int, accn: str) -> dict[str, Any]:
    return {
        "end": f"{fy}-12-31",
        "val": val,
        "fy": fy,
        "fp": "FY",
        "form": "10-K",
        "accn": accn,
        "filed": f"{fy + 1}-02-15",
    }


def _company(shares_by_year: dict[int, float], cover_by_year: dict[int, float]) -> dict[str, Any]:
    years = sorted(shares_by_year)
    return {
        "cik": 1,
        "entityName": "Synthetic",
        "facts": {
            "us-gaap": {
                "Revenues": {"units": {"USD": [_row(1e9, fy, f"a-{fy}") for fy in years]}},
                "NetIncomeLoss": {"units": {"USD": [_row(NI, fy, f"a-{fy}") for fy in years]}},
                "EarningsPerShareDiluted": {
                    "units": {"USD/shares": [_row(EPS, fy, f"a-{fy}") for fy in years]}
                },
                "WeightedAverageNumberOfDilutedSharesOutstanding": {
                    "units": {"shares": [_row(shares_by_year[fy], fy, f"a-{fy}") for fy in years]}
                },
            },
            "dei": {
                "EntityCommonStockSharesOutstanding": {
                    "units": {
                        "shares": [{"accn": f"a-{fy}", "val": v} for fy, v in cover_by_year.items()]
                    }
                }
            },
        },
    }


def test_history_parser_repairs_corroborated_year_and_records_k() -> None:
    facts = _company(
        {2022: SHARES, 2023: SHARES / 1_000, 2024: SHARES},
        {2022: SHARES, 2023: SHARES, 2024: SHARES},
    )
    history = parse_company_facts_history(facts, "SYN")
    by_fy = {y.fiscal_year: y for y in history.years}
    assert by_fy[2023].shares_diluted == SHARES
    assert by_fy[2023].shares_scale_repair == -1
    assert by_fy[2022].shares_scale_repair is None
    assert by_fy[2022].shares_diluted == SHARES


def test_history_parser_leaves_uncorroborated_year_as_filed() -> None:
    facts = _company({2023: SHARES / 1_000}, {})
    year = parse_company_facts_history(facts, "SYN").years[0]
    assert year.shares_diluted == SHARES / 1_000
    assert year.shares_scale_repair is None


def test_repair_field_excluded_from_dump_when_none() -> None:
    facts = _company({2023: SHARES}, {2023: SHARES})
    year = parse_company_facts_history(facts, "SYN").years[0]
    assert "shares_scale_repair" not in year.model_dump()


def test_cover_by_accn_skips_malformed_rows() -> None:
    facts = _dei(
        [
            {"accn": "a", "val": 5.0},
            {"accn": "a"},
            {"accn": "b", "val": "n/a"},
            {"val": 9.0},
            {"accn": None, "val": 9.0},
        ]
    )
    assert cover_shares_by_accn(facts) == {"a": 5.0}


def test_history_parser_uses_cover_from_restating_filing_accn() -> None:
    facts = _company({2023: SHARES / 1_000}, {})
    gaap = facts["facts"]["us-gaap"]
    restated = _row(SHARES / 1_000, 2023, "later")
    restated["filed"] = "2025-02-15"
    gaap["WeightedAverageNumberOfDilutedSharesOutstanding"]["units"]["shares"].append(restated)
    # Original filing's cover disagrees with the repair; the restating filing's cover agrees.
    facts["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"] = [
        {"accn": "a-2023", "val": SHARES / 1_000},
        {"accn": "later", "val": SHARES},
    ]
    year = parse_company_facts_history(facts, "SYN").years[0]
    assert year.shares_scale_repair == -1
    assert year.shares_diluted == SHARES


def test_history_parser_ignores_cover_from_other_accn() -> None:
    facts = _company({2023: SHARES / 1_000}, {})
    facts["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"] = [
        {"accn": "unrelated", "val": SHARES}
    ]
    year = parse_company_facts_history(facts, "SYN").years[0]
    assert year.shares_scale_repair is None


def test_repaired_year_clears_identity_gross_flag() -> None:
    facts = _company({2023: SHARES / 1_000}, {2023: SHARES})
    unrepaired = _company({2023: SHARES / 1_000}, {})
    assert not identity_gross(parse_company_facts_history(facts, "SYN").years[0])
    assert identity_gross(parse_company_facts_history(unrepaired, "SYN").years[0])


def test_repaired_prior_year_restores_piotroski_no_dilution() -> None:
    shares = {2022: SHARES / 1_000, 2023: SHARES}
    repaired = _company(shares, {2022: SHARES, 2023: SHARES})
    unrepaired = _company(shares, {})
    assert piotroski_f_score(parse_company_facts_history(repaired, "SYN")).no_dilution
    assert not piotroski_f_score(parse_company_facts_history(unrepaired, "SYN")).no_dilution


def test_scale_suspect_flags_scale_pattern_only() -> None:
    assert scale_suspect(EPS, SHARES / 1_000, NI)
    assert scale_suspect(EPS, SHARES * 1_000_000, NI)
    assert not scale_suspect(EPS, SHARES, NI)
    assert not scale_suspect(EPS / 4, SHARES, NI)  # sub-annual EPS
    assert not scale_suspect(-EPS, SHARES, NI)  # sign
    assert not scale_suspect(EPS, SHARES / 1_000, 500_000.0)  # not checkable
    assert not scale_suspect(None, SHARES, NI)


def test_scale_suspect_boundaries_both_signs_of_k() -> None:
    edge = 1.25
    for k in (-2, -1, 1, 2):
        center = SHARES * 10 ** (3 * k)
        assert scale_suspect(EPS, center * edge * 0.999, NI)
        assert scale_suspect(EPS, center / edge * 1.001, NI)
        assert not scale_suspect(EPS, center * edge * 1.01, NI)
        assert not scale_suspect(EPS, center / edge / 1.01, NI)
