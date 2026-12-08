"""ADR-441: a component excluded because of a sign counts as 0 cheapness; data gaps still drop."""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
from app.research.fundamentals.record import FundamentalRecord, compute_fundamental_record
from app.research.valuation import UndervaluationScore, score_valuation
from app.research.valuation.intrinsic_value import DcfAssumptions
from app.research.valuation.score import (
    NON_POSITIVE_CASH_FLOW_FLAG,
    NON_POSITIVE_EPS_FLAG,
    VALUATION_POLICY,
)

_FLAT = DcfAssumptions(
    discount_rate=0.10, terminal_growth=0.0, projection_years=2, max_growth=0.0, min_growth=0.0
)


def _year(
    fy: int,
    *,
    eps: float | None,
    price: float,
    revenue: float = 1000.0,
    fcf: float | None = 500.0,
    net_income: float | None = None,
) -> AnnualFundamentals:
    return AnnualFundamentals(
        fiscal_year=fy,
        revenue=revenue,
        eps=eps,
        price=price,
        shares_diluted=100.0,
        free_cash_flow=fcf,
        net_income=net_income,
    )


def _history(years: list[AnnualFundamentals]) -> FundamentalsHistory:
    return FundamentalsHistory(
        symbol="LOSS",
        cik=1,
        entity_name="Loss Co",
        form="10-K",
        accession_number="a-1",
        source_url="https://sec.gov/x",
        years=tuple(years),
    )


def _loss_maker() -> FundamentalsHistory:
    # Profitable history, then a loss year at the lowest P/S of its history, cash-burning.
    return _history(
        [
            _year(2022, eps=4.0, price=40.0),
            _year(2023, eps=5.0, price=50.0),
            _year(2024, eps=-2.0, price=5.0, fcf=-300.0, net_income=-200.0),
        ]
    )


def test_score_valuation_given_loss_and_cash_burn_scores_both_components_zero() -> None:
    result = score_valuation(_loss_maker(), price=5.0, assumptions=_FLAT)
    assert result.ps_percentile == pytest.approx(0.0)
    assert result.score == pytest.approx(1 / 3)
    assert NON_POSITIVE_EPS_FLAG in result.flags
    assert NON_POSITIVE_CASH_FLOW_FLAG in result.flags


def test_score_valuation_given_finding_365_shape_caps_value_at_one_third() -> None:
    result = score_valuation(_loss_maker(), price=1.0, assumptions=_FLAT)
    assert result.score is not None
    assert result.score <= 1 / 3 + 1e-12


def test_score_valuation_given_loss_without_pe_history_still_zeroes_pe() -> None:
    history = _history(
        [
            _year(2023, eps=-1.0, price=50.0),
            _year(2024, eps=-2.0, price=40.0),
        ]
    )
    result = score_valuation(history, price=40.0, assumptions=_FLAT)
    assert NON_POSITIVE_EPS_FLAG in result.flags
    # FCF stays positive: 500 / 0.10 / 100 shares = 50/share -> margin (50-40)/50 = 0.2.
    assert result.margin_of_safety == pytest.approx(0.2)
    assert result.pe_percentile is None


def test_score_valuation_given_profitable_negative_fcf_sets_margin_of_safety_zero() -> None:
    history = _history(
        [
            _year(2022, eps=4.0, price=40.0),
            _year(2023, eps=5.0, price=50.0),
            _year(2024, eps=5.0, price=60.0, fcf=-100.0),
        ]
    )
    result = score_valuation(history, price=55.0, assumptions=_FLAT)
    assert result.margin_of_safety == pytest.approx(0.0)
    assert result.intrinsic_value_per_share is None
    assert NON_POSITIVE_CASH_FLOW_FLAG in result.flags
    assert NON_POSITIVE_EPS_FLAG not in result.flags
    # mean of P/E 1/3, P/S 1/3, MoS 0.
    assert result.score == pytest.approx(2 / 9)


def test_score_valuation_given_net_income_proxy_loss_sets_margin_of_safety_zero() -> None:
    history = _history(
        [
            _year(2023, eps=4.0, price=40.0, fcf=None, net_income=400.0),
            _year(2024, eps=-1.0, price=30.0, fcf=None, net_income=-100.0),
        ]
    )
    result = score_valuation(history, price=30.0, assumptions=_FLAT)
    assert result.margin_of_safety == pytest.approx(0.0)
    assert NON_POSITIVE_CASH_FLOW_FLAG in result.flags


def test_score_valuation_given_profitable_positive_fcf_is_unchanged() -> None:
    history = _history(
        [
            _year(2022, eps=4.0, price=40.0, revenue=1000.0, fcf=500.0),
            _year(2023, eps=5.0, price=50.0, revenue=1100.0, fcf=550.0),
            _year(2024, eps=5.0, price=60.0, revenue=1200.0, fcf=600.0),
        ]
    )
    result = score_valuation(history, price=55.0, assumptions=_FLAT)
    assert result.score == pytest.approx(0.25)
    assert result.flags == []


def test_score_valuation_given_missing_eps_still_drops_pe() -> None:
    history = _history(
        [
            _year(2023, eps=4.0, price=40.0),
            _year(2024, eps=None, price=30.0),
        ]
    )
    result = score_valuation(history, price=30.0, assumptions=_FLAT)
    assert NON_POSITIVE_EPS_FLAG not in result.flags
    # P/E dropped (not zeroed): P/S at its own low + margin (50-30)/50 = 0.4.
    assert result.pe_percentile is None
    assert result.ps_percentile == pytest.approx(0.0)
    assert result.margin_of_safety == pytest.approx(0.4)
    assert result.score == pytest.approx((1.0 + 0.4) / 2)


def test_score_valuation_given_missing_cash_flow_still_drops_dcf() -> None:
    history = _history(
        [
            _year(2023, eps=4.0, price=40.0, fcf=None),
            _year(2024, eps=5.0, price=30.0, fcf=None),
        ]
    )
    result = score_valuation(history, price=30.0, assumptions=_FLAT)
    assert result.margin_of_safety is None
    assert NON_POSITIVE_CASH_FLOW_FLAG not in result.flags


def test_score_valuation_given_non_positive_revenue_still_drops_ps() -> None:
    history = _history(
        [
            _year(2023, eps=4.0, price=40.0),
            _year(2024, eps=-1.0, price=30.0, revenue=0.0, fcf=-10.0),
        ]
    )
    result = score_valuation(history, price=30.0, assumptions=_FLAT)
    assert result.ps_percentile is None
    # Only the two sign components remain, both zero.
    assert result.score == pytest.approx(0.0)


def test_score_valuation_given_identity_gross_negative_eps_still_drops_pe() -> None:
    # EPS x shares (-2 x 100 = -200) grossly disagrees with net income 5M (ADR-430).
    history = _history(
        [
            _year(2023, eps=4.0, price=40.0, net_income=400.0),
            _year(2024, eps=-2.0, price=30.0, fcf=-50.0, net_income=5_000_000.0),
        ]
    )
    result = score_valuation(history, price=30.0, assumptions=_FLAT)
    assert NON_POSITIVE_EPS_FLAG not in result.flags
    assert result.pe_percentile is None
    # A reported FCF's sign does not depend on EPS or shares, so it still zeroes the margin.
    assert NON_POSITIVE_CASH_FLOW_FLAG in result.flags
    assert result.margin_of_safety == pytest.approx(0.0)


def test_score_valuation_given_identity_gross_net_income_proxy_drops_dcf() -> None:
    # No FCF: the DCF base is the gross latest net income, whose sign cannot be trusted (ADR-430).
    history = _history(
        [
            _year(2023, eps=4.0, price=40.0, fcf=None, net_income=400.0),
            _year(2024, eps=2.0, price=30.0, fcf=None, net_income=-5_000_000.0),
        ]
    )
    result = score_valuation(history, price=30.0, assumptions=_FLAT)
    assert NON_POSITIVE_CASH_FLOW_FLAG not in result.flags
    assert result.margin_of_safety is None


def test_score_valuation_given_loss_with_no_other_component_scores_zero_not_none() -> None:
    # Before ADR-441 this row had no component and scored None; a loss now scores 0.
    history = _history([_year(2024, eps=-1.0, price=30.0, fcf=None, net_income=None)])
    result = score_valuation(history, price=30.0, assumptions=_FLAT)
    assert result.score == pytest.approx(0.0)


def test_score_valuation_given_positive_eps_without_history_still_drops_pe() -> None:
    history = _history([_year(2024, eps=5.0, price=30.0, fcf=None)])
    result = score_valuation(history, price=30.0, assumptions=_FLAT)
    assert result.pe_percentile is None
    assert NON_POSITIVE_EPS_FLAG not in result.flags


def test_score_valuation_given_negative_base_and_missing_shares_zeroes_margin() -> None:
    year = AnnualFundamentals(
        fiscal_year=2024,
        revenue=1000.0,
        eps=5.0,
        price=30.0,
        shares_diluted=None,
        free_cash_flow=-100.0,
    )
    result = score_valuation(_history([year]), price=30.0, assumptions=_FLAT)
    assert result.margin_of_safety == pytest.approx(0.0)
    assert NON_POSITIVE_CASH_FLOW_FLAG in result.flags


# Magnitudes below 1e-3 overflow P/E or the margin to infinity, a pre-existing arithmetic
# limit that ADR-441 does not touch; the property covers economically meaningful inputs.
def _signed(bound: float) -> st.SearchStrategy[float]:
    return st.floats(min_value=-bound, max_value=bound, allow_subnormal=False).filter(
        lambda x: x == 0.0 or abs(x) >= 1e-3
    )


@settings(deadline=None)
@given(
    eps=_signed(10.0),
    fcf=_signed(1000.0),
    price=st.floats(min_value=1.0, max_value=100.0),
)
def test_score_valuation_property_score_stays_in_unit_interval(
    eps: float, fcf: float, price: float
) -> None:
    history = _history(
        [
            _year(2022, eps=4.0, price=40.0),
            _year(2023, eps=5.0, price=50.0),
            _year(2024, eps=eps, price=price, fcf=fcf, net_income=eps * 100.0),
        ]
    )
    result = score_valuation(history, price=price, assumptions=_FLAT)
    assert result.score is not None
    assert 0.0 <= result.score <= 1.0
    if eps <= 0 and fcf <= 0:
        assert result.score <= 1 / 3 + 1e-12


def test_fundamental_record_carries_valuation_policy() -> None:
    record = compute_fundamental_record(_loss_maker(), price=5.0)
    assert record.valuation_policy == VALUATION_POLICY
    assert compute_fundamental_record(_loss_maker()).valuation_policy is None


def test_fundamental_record_without_policy_field_loads_as_unknown() -> None:
    dumped = compute_fundamental_record(_loss_maker(), price=5.0).model_dump()
    dumped.pop("valuation_policy")
    assert FundamentalRecord.model_validate(dumped).valuation_policy is None


def test_score_valuation_records_policy_version() -> None:
    result = score_valuation(_loss_maker(), price=5.0, assumptions=_FLAT)
    assert result.valuation_policy == VALUATION_POLICY == "ADR-441"


def test_undervaluation_score_without_policy_field_loads_as_pre_adr_441() -> None:
    dumped = score_valuation(_loss_maker(), price=5.0, assumptions=_FLAT).model_dump()
    dumped.pop("valuation_policy")
    assert UndervaluationScore.model_validate(dumped).valuation_policy == "ADR-022"
