"""Paper-inspired fundamental quality scorers over `FundamentalsHistory` (ADR-029 Layer 2).

- Piotroski-inspired F-Score: defaults to same-year-asset ROA (FINDING-324);
  optional attributed beginning-assets NetIncomeLoss proxy (ADR-423).
- Gross profitability (Novy-Marx 2013): gross profit / total assets.
- Financial safety: a leverage + liquidity distress PROXY from available data (a full Altman Z needs
  EBIT + market cap we do not yet pull -- deferred; documented honestly, rule 6).
- QualityScore: a composite carrying the raw components + a standalone [0,1] blend.

All pure and network-free. Missing inputs never award a point (conservative); every score flags
what it could not compute and cites its source. Nothing here predicts -- it flags potential quality.
"""

import math
from fractions import Fraction
from numbers import Integral
from typing import Protocol, cast

from pydantic import BaseModel, ConfigDict, Field

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
from app.data.roa_evidence import BeginningAssetsROAEvidence, bind_roa_evidence
from app.data.shares_scale import scale_suspect


def _ratio(numerator: float | None, denominator: float | None) -> float | None:
    """Safe division: None if either operand is None or the denominator is zero."""
    if numerator is None or denominator is None or denominator == 0:
        return None
    return numerator / denominator


class FScore(BaseModel):
    """Nine-point financial-health proxy inspired by Piotroski (2000), with components exposed.

    Default same-year asset scaling differs from the paper's beginning-assets ROA (FINDING-324).
    An explicit source-attributed beginning-assets mode retains a conditional income proxy.
    A signal is False when its inputs are missing (never award a point on absent data).
    """

    model_config = ConfigDict(frozen=True)

    score: int
    roa_positive: bool
    cfo_positive: bool
    delta_roa_positive: bool
    accruals_quality: bool  # CFO/assets > ROA (earnings backed by cash, not accruals)
    delta_leverage_negative: bool
    delta_current_ratio_positive: bool
    no_dilution: bool
    delta_gross_margin_positive: bool
    delta_asset_turnover_positive: bool


class SafetyScore(BaseModel):
    """Leverage/liquidity distress proxy (ADR-029). NOTE: a full Altman Z-Score needs EBIT and
    market capitalization we do not yet pull, so this is a proxy from balance-sheet data only
    (deferred to a later data extension). Lower leverage + higher current ratio + no accumulated
    deficit = safer."""

    model_config = ConfigDict(frozen=True, allow_inf_nan=False)

    leverage_ratio: float | None  # total liabilities / total assets (lower = safer)
    current_ratio: float | None  # current assets / current liabilities (higher = safer)
    negative_retained_earnings: bool | None  # accumulated deficit -> a distress flag


class QualityScore(BaseModel):
    """Composite fundamental quality (ADR-029), citing Piotroski (2000) + Novy-Marx (2013). Carries
    the raw components and a standalone `score` in [0,1] blending the available legs (F-Score,
    gross profitability, safety). Cross-sectional percentile ranking happens in a later layer;
    here `score` is the single-company blend. `flags` records what could not be computed (rule 6)."""

    model_config = ConfigDict(frozen=True)

    score: float | None
    f_score: FScore
    gross_profitability: float | None
    safety: SafetyScore
    flags: list[str] = []
    roa_evidence: BeginningAssetsROAEvidence | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class _ExactRatioScalar(Protocol):
    def as_integer_ratio(self) -> object: ...


def _piotroski_exact_operand(value: object, signal: str) -> Fraction:
    """Use accepted scalar precision; trust the standard exact-ratio protocol."""
    if isinstance(value, Integral):
        return Fraction(int(value), 1)
    message = f"{signal} requires exact operand ratios for Piotroski F-score"
    try:
        pair = cast(_ExactRatioScalar, value).as_integer_ratio()
    except (AttributeError, TypeError, ValueError, OverflowError):
        raise ValueError(message) from None
    if not isinstance(pair, tuple) or len(pair) != 2:
        raise ValueError(message)
    numerator, denominator = pair
    if (
        isinstance(numerator, bool)
        or isinstance(denominator, bool)
        or not isinstance(numerator, Integral)
        or not isinstance(denominator, Integral)
        or denominator == 0
    ):
        raise ValueError(message)
    return Fraction(int(numerator), int(denominator))


def piotroski_f_score(
    history: FundamentalsHistory, *, roa_evidence: BeginningAssetsROAEvidence | None = None
) -> FScore:
    """Piotroski-inspired proxy from the two most-recent selected years (t = latest, t-1 = prior).

    Default ROA uses same-year assets (FINDING-324). Explicit ADR-423 evidence supplies
    beginning balances without claiming original-filing audit or paper-numerator equivalence.
    With fewer than two years, or when a component's inputs are missing, that component scores 0."""
    evidence = bind_roa_evidence(history, roa_evidence) if roa_evidence is not None else None
    years: tuple[AnnualFundamentals, ...] = tuple(history.years)
    if len(years) < 2:
        return FScore(
            score=0,
            roa_positive=False,
            cfo_positive=False,
            delta_roa_positive=False,
            accruals_quality=False,
            delta_leverage_negative=False,
            delta_current_ratio_positive=False,
            no_dilution=False,
            delta_gross_margin_positive=False,
            delta_asset_turnover_positive=False,
        )
    t, p = years[-1], years[-2]
    # A gap in the filer's annual history (fiscal-year-end change, a restated filing that drops
    # a year) means years[-2] is not necessarily t's immediately preceding fiscal year. Trend
    # signals require a true year-over-year comparison; a non-adjacent p is treated the same as
    # a missing prior year (conservative: never award a point on an unverifiable comparison).
    p_adjacent = p.fiscal_year == t.fiscal_year - 1

    operands = [
        ("latest.net_income", t.net_income),
        ("latest.total_assets", t.total_assets),
        ("latest.operating_cash_flow", t.operating_cash_flow),
        ("latest.long_term_debt", t.long_term_debt),
        ("latest.total_current_assets", t.total_current_assets),
        ("latest.total_current_liabilities", t.total_current_liabilities),
        ("latest.gross_profit", t.gross_profit),
        ("latest.revenue", t.revenue),
    ]
    if p_adjacent:
        operands.extend(
            [
                ("latest.shares_diluted", t.shares_diluted),
                ("prior.net_income", p.net_income),
                ("prior.total_assets", p.total_assets),
                ("prior.long_term_debt", p.long_term_debt),
                ("prior.total_current_assets", p.total_current_assets),
                ("prior.total_current_liabilities", p.total_current_liabilities),
                ("prior.gross_profit", p.gross_profit),
                ("prior.revenue", p.revenue),
                ("prior.shares_diluted", p.shares_diluted),
            ]
        )
    for field, value in operands:
        if value is not None and not math.isfinite(value):
            raise ValueError(f"{field} must be finite for Piotroski F-score")

    roa_assets_t = evidence.groups[5].value if evidence is not None else t.total_assets
    roa_assets_p = evidence.groups[3].value if evidence is not None else p.total_assets
    roa_t = _ratio(t.net_income, roa_assets_t)
    roa_p = _ratio(p.net_income, roa_assets_p) if p_adjacent else None
    cfo_over_assets_t = _ratio(t.operating_cash_flow, roa_assets_t)
    lev_t = _ratio(t.long_term_debt, t.total_assets)
    lev_p = _ratio(p.long_term_debt, p.total_assets) if p_adjacent else None
    cr_t = _ratio(t.total_current_assets, t.total_current_liabilities)
    cr_p = _ratio(p.total_current_assets, p.total_current_liabilities) if p_adjacent else None
    gm_t = _ratio(t.gross_profit, t.revenue)
    gm_p = _ratio(p.gross_profit, p.revenue) if p_adjacent else None
    at_t = _ratio(t.revenue, t.total_assets)
    at_p = _ratio(p.revenue, p.total_assets) if p_adjacent else None

    for ratio_name, ratio in (
        ("roa_t", roa_t),
        ("roa_p", roa_p),
        ("cfo_over_assets_t", cfo_over_assets_t),
        ("lev_t", lev_t),
        ("lev_p", lev_p),
        ("cr_t", cr_t),
        ("cr_p", cr_p),
        ("gm_t", gm_t),
        ("gm_p", gm_p),
        ("at_t", at_t),
        ("at_p", at_p),
    ):
        if ratio is not None and not math.isfinite(ratio):
            raise ValueError(f"{ratio_name} must be finite for Piotroski F-score")

    for ratio_name, ratio, numerator, denominator in (
        ("roa_t", roa_t, t.net_income, roa_assets_t),
        ("roa_p", roa_p, p.net_income, roa_assets_p),
        ("cfo_over_assets_t", cfo_over_assets_t, t.operating_cash_flow, roa_assets_t),
        ("lev_t", lev_t, t.long_term_debt, t.total_assets),
        ("lev_p", lev_p, p.long_term_debt, p.total_assets),
        ("cr_t", cr_t, t.total_current_assets, t.total_current_liabilities),
        ("cr_p", cr_p, p.total_current_assets, p.total_current_liabilities),
        ("gm_t", gm_t, t.gross_profit, t.revenue),
        ("gm_p", gm_p, p.gross_profit, p.revenue),
        ("at_t", at_t, t.revenue, t.total_assets),
        ("at_p", at_p, p.revenue, p.total_assets),
    ):
        if (
            ratio is not None
            and ratio == 0.0
            and numerator is not None
            and denominator is not None
            and numerator != 0.0
            and denominator != 0.0
        ):
            raise ValueError(f"{ratio_name} must not underflow to zero for Piotroski F-score")

    for signal, left, right, a, b, c, d, decreasing in (
        (
            "delta_roa_positive",
            roa_t,
            roa_p,
            t.net_income,
            roa_assets_t,
            p.net_income,
            roa_assets_p,
            False,
        ),
        (
            "accruals_quality",
            cfo_over_assets_t,
            roa_t,
            t.operating_cash_flow,
            roa_assets_t,
            t.net_income,
            roa_assets_t,
            False,
        ),
        (
            "delta_leverage_negative",
            lev_t,
            lev_p,
            t.long_term_debt,
            t.total_assets,
            p.long_term_debt,
            p.total_assets,
            True,
        ),
        (
            "delta_current_ratio_positive",
            cr_t,
            cr_p,
            t.total_current_assets,
            t.total_current_liabilities,
            p.total_current_assets,
            p.total_current_liabilities,
            False,
        ),
        (
            "delta_gross_margin_positive",
            gm_t,
            gm_p,
            t.gross_profit,
            t.revenue,
            p.gross_profit,
            p.revenue,
            False,
        ),
        (
            "delta_asset_turnover_positive",
            at_t,
            at_p,
            t.revenue,
            t.total_assets,
            p.revenue,
            p.total_assets,
            False,
        ),
    ):
        if left is None or right is None:
            continue
        exact_left = _piotroski_exact_operand(a, signal) / _piotroski_exact_operand(b, signal)
        exact_right = _piotroski_exact_operand(c, signal) / _piotroski_exact_operand(d, signal)
        native = left < right if decreasing else left > right
        exact = exact_left < exact_right if decreasing else exact_left > exact_right
        if native != exact:
            raise ValueError(f"{signal} must preserve exact operand ordering for Piotroski F-score")

    roa_positive = roa_t is not None and roa_t > 0
    cfo_positive = t.operating_cash_flow is not None and t.operating_cash_flow > 0
    delta_roa_positive = roa_t is not None and roa_p is not None and roa_t > roa_p
    accruals_quality = (
        cfo_over_assets_t is not None and roa_t is not None and cfo_over_assets_t > roa_t
    )
    delta_leverage_negative = lev_t is not None and lev_p is not None and lev_t < lev_p
    delta_current_ratio_positive = cr_t is not None and cr_p is not None and cr_t > cr_p
    # A shares-scale suspect year makes the comparison unverifiable (ADR-433).
    no_dilution = (
        p_adjacent
        and not scale_suspect(t.eps, t.shares_diluted, t.net_income)
        and not scale_suspect(p.eps, p.shares_diluted, p.net_income)
        and t.shares_diluted is not None
        and p.shares_diluted is not None
        and t.shares_diluted <= p.shares_diluted
    )
    delta_gross_margin_positive = gm_t is not None and gm_p is not None and gm_t > gm_p
    delta_asset_turnover_positive = at_t is not None and at_p is not None and at_t > at_p

    signals = [
        roa_positive,
        cfo_positive,
        delta_roa_positive,
        accruals_quality,
        delta_leverage_negative,
        delta_current_ratio_positive,
        no_dilution,
        delta_gross_margin_positive,
        delta_asset_turnover_positive,
    ]
    return FScore(
        score=sum(signals),
        roa_positive=roa_positive,
        cfo_positive=cfo_positive,
        delta_roa_positive=delta_roa_positive,
        accruals_quality=accruals_quality,
        delta_leverage_negative=delta_leverage_negative,
        delta_current_ratio_positive=delta_current_ratio_positive,
        no_dilution=no_dilution,
        delta_gross_margin_positive=delta_gross_margin_positive,
        delta_asset_turnover_positive=delta_asset_turnover_positive,
    )


def gross_profitability(history: FundamentalsHistory) -> float | None:
    """Novy-Marx (2013) gross profitability: latest-year gross profit / total assets. The single
    best-known quality signal for future returns; None when either input is missing/zero."""
    if not history.years:
        return None
    latest = history.years[-1]
    for field, value in (
        ("gross_profit", latest.gross_profit),
        ("total_assets", latest.total_assets),
    ):
        if value is not None and not math.isfinite(value):
            raise ValueError(f"{field} must be finite for gross profitability")
    return _ratio(latest.gross_profit, latest.total_assets)


def financial_safety(history: FundamentalsHistory) -> SafetyScore:
    """Leverage/liquidity distress proxy from the latest year (ADR-029; a full Altman Z is deferred
    -- it needs EBIT + market cap we do not yet pull). Total liabilities is the accounting identity
    total_assets - total_equity."""
    if not history.years:
        return SafetyScore(leverage_ratio=None, current_ratio=None, negative_retained_earnings=None)
    latest = history.years[-1]
    for field, value in (
        ("total_assets", latest.total_assets),
        ("total_equity", latest.total_equity),
        ("total_current_assets", latest.total_current_assets),
        ("total_current_liabilities", latest.total_current_liabilities),
        ("retained_earnings", latest.retained_earnings),
    ):
        if value is not None and not math.isfinite(value):
            raise ValueError(f"{field} must be finite for financial safety")
    total_liabilities: float | None = None
    if latest.total_assets is not None and latest.total_equity is not None:
        total_liabilities = latest.total_assets - latest.total_equity
    leverage_ratio = _ratio(total_liabilities, latest.total_assets)
    current_ratio = _ratio(latest.total_current_assets, latest.total_current_liabilities)
    negative_retained_earnings = (
        None if latest.retained_earnings is None else latest.retained_earnings < 0
    )
    return SafetyScore(
        leverage_ratio=leverage_ratio,
        current_ratio=current_ratio,
        negative_retained_earnings=negative_retained_earnings,
    )


def _clip(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def quality_score(
    history: FundamentalsHistory, *, roa_evidence: BeginningAssetsROAEvidence | None = None
) -> QualityScore:
    """Composite fundamental quality (ADR-029): carry the raw F-Score / gross profitability / safety,
    plus a standalone [0,1] `score` = mean of the AVAILABLE normalized legs. A leg with no inputs is
    dropped; the F-Score leg is always available, so `score` is only None if the history is empty."""
    evidence = bind_roa_evidence(history, roa_evidence) if roa_evidence is not None else None
    f = (
        piotroski_f_score(history, roa_evidence=evidence)
        if evidence is not None
        else piotroski_f_score(history)
    )
    gp = gross_profitability(history)
    safety = financial_safety(history)
    flags: list[str] = []

    legs: list[float] = []
    if history.years:
        legs.append(f.score / 9.0)  # profitability + leverage + efficiency, in [0,1]
    else:
        flags.append("no fundamentals history")

    if gp is not None:
        # profitability rarely exceeds ~50% of assets; map [0, 0.5] -> [0, 1].
        legs.append(_clip(gp, 0.0, 0.5) / 0.5)
    else:
        flags.append("gross profitability unavailable")

    safety_parts: list[float] = []
    if safety.leverage_ratio is not None:
        safety_parts.append(_clip(1.0 - safety.leverage_ratio, 0.0, 1.0))
    if safety.current_ratio is not None:
        safety_parts.append(_clip(safety.current_ratio / 3.0, 0.0, 1.0))
    if safety.negative_retained_earnings is not None:
        safety_parts.append(0.0 if safety.negative_retained_earnings else 1.0)
    if safety_parts:
        legs.append(sum(safety_parts) / len(safety_parts))
    else:
        flags.append("financial safety unavailable")

    score = sum(legs) / len(legs) if legs else None
    return QualityScore(
        score=score,
        f_score=f,
        gross_profitability=gp,
        safety=safety,
        flags=flags,
        roa_evidence=evidence,
    )
