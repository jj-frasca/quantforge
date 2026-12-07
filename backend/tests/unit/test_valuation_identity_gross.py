"""ADR-430: years whose EPS x diluted shares grossly disagrees with net income (FINDING-359)
are dropped from own-history multiples; a gross latest year suppresses current ratios and DCF."""

import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
from app.research.valuation import score_valuation
from app.research.valuation.intrinsic_value import DcfAssumptions
from app.research.valuation.multiples import compute_multiples, identity_gross

_FLAT = DcfAssumptions(
    discount_rate=0.10, terminal_growth=0.0, projection_years=2, max_growth=0.0, min_growth=0.0
)


def _history(years: list[AnnualFundamentals]) -> FundamentalsHistory:
    return FundamentalsHistory(
        symbol="AAPL",
        cik=320193,
        entity_name="Apple Inc.",
        form="10-K",
        accession_number="a-2024",
        source_url="https://sec.gov/x",
        years=tuple(years),
    )


def _y(
    fy: int,
    *,
    eps: float | None = 4.0,
    shares: float | None = 1e7,
    net_income: float | None = 4e7,
    price: float = 40.0,
    revenue: float = 4e8,
    fcf: float | None = 4e7,
) -> AnnualFundamentals:
    return AnnualFundamentals(
        fiscal_year=fy,
        revenue=revenue,
        eps=eps,
        shares_diluted=shares,
        net_income=net_income,
        price=price,
        free_cash_flow=fcf,
    )


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({}, False),
        ({"shares": 1e4}, True),  # shares tagged in thousands
        ({"eps": 1.0}, True),  # sub-annual EPS, rho 0.25
        ({"eps": -4.0}, True),  # sign disagreement
        ({"eps": 2.0}, False),  # rho exactly 0.5: |ln rho| == ln 2 is not gross
        ({"eps": 8.0}, False),  # rho exactly 2
        ({"net_income": 9e5, "shares": 1e4}, False),  # |NI| < $1M: not checkable
        ({"net_income": None}, False),
        ({"eps": None}, False),
        ({"shares": None}, False),
        ({"eps": 0.0}, False),
    ],
)
def test_identity_gross_classifies_per_finding_359(
    kwargs: dict[str, float | None], expected: bool
) -> None:
    assert identity_gross(_y(2024, **kwargs)) is expected  # type: ignore[arg-type]


def test_identity_gross_given_cent_rounding_doubt_is_not_gross() -> None:
    # rho 0.435 at eps 0.01, but at eps 0.015 rho 0.65 is not gross -> rounding, not gross.
    assert not identity_gross(_y(2024, eps=0.01, shares=1e8, net_income=2.3e6))


def test_identity_gross_given_overflowing_rho_is_gross() -> None:
    assert identity_gross(_y(2024, eps=1e300, shares=1e300, net_income=1e6))


def test_identity_gross_given_non_finite_operand_is_not_checkable() -> None:
    assert not identity_gross(_y(2024, eps=math.nan))


def test_compute_multiples_drops_gross_history_year_from_both_histories() -> None:
    clean = compute_multiples(_history([_y(2022), _y(2023), _y(2024)]), price=50.0)
    guarded = compute_multiples(_history([_y(2022), _y(2023, shares=1e4), _y(2024)]), price=50.0)
    assert (clean.pe_history_n, clean.ps_history_n) == (3, 3)
    assert (guarded.pe_history_n, guarded.ps_history_n) == (2, 2)


def test_compute_multiples_given_gross_latest_year_suppresses_current_ratios() -> None:
    result = compute_multiples(_history([_y(2022), _y(2023), _y(2024, shares=1e4)]), 50.0)
    assert result.pe_ratio is None and result.pe_percentile is None
    assert result.ps_ratio is None and result.ps_percentile is None
    assert any("ADR-430" in f for f in result.flags)


def test_compute_multiples_given_non_finite_price_in_gross_year_still_raises() -> None:
    with pytest.raises(ValueError, match="finite"):
        compute_multiples(
            _history([_y(2022), _y(2023, shares=1e4, price=math.nan), _y(2024)]), 50.0
        )


def test_score_valuation_given_gross_latest_year_drops_dcf_and_cannot_score() -> None:
    clean = score_valuation(_history([_y(2022), _y(2023), _y(2024)]), 30.0, assumptions=_FLAT)
    assert clean.margin_of_safety is not None
    result = score_valuation(
        _history([_y(2022), _y(2023), _y(2024, shares=1e4)]), 30.0, assumptions=_FLAT
    )
    assert result.intrinsic_value_per_share is None
    assert result.margin_of_safety is None
    assert result.score is None
    assert any("ADR-430" in f for f in result.flags)


def test_score_valuation_given_gross_history_year_only_keeps_dcf() -> None:
    result = score_valuation(
        _history([_y(2022, eps=1.0), _y(2023), _y(2024)]), 30.0, assumptions=_FLAT
    )
    assert result.margin_of_safety is not None
    assert result.score is not None


@given(
    eps=st.floats(min_value=0.05, max_value=500.0),
    shares=st.floats(min_value=1e8, max_value=1e10),
    k=st.floats(min_value=0.8, max_value=1.25),
)
def test_identity_gross_property_consistent_years_pass_and_thousandfold_shares_fail(
    eps: float, shares: float, k: float
) -> None:
    net_income = eps * shares * k
    assert not identity_gross(_y(2024, eps=eps, shares=shares, net_income=net_income))
    assert identity_gross(_y(2024, eps=eps, shares=shares * 1000, net_income=net_income))
