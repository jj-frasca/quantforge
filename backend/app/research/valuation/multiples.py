"""Valuation multiples ranked against a company's OWN history (ADR-022).

The *current* P/E and P/S (from the live price and the latest filing) are percentile-ranked
within the company's historical distribution of that multiple — each past year's price joined
with that year's figure. A low percentile flags "cheap versus its own past". Peer-relative
multiples and EV/EBITDA are deferred (ADR-022). Honest per rule 6 — it flags a potential signal.
"""

import math
from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory

# FINDING-359's frozen classifier; not tuned on its data (ADR-430).
_MIN_CHECKABLE_NET_INCOME = 1_000_000.0
_EPS_HALF_CENT = 0.005
_GROSS_LOG_RATIO = math.log(2)
IDENTITY_GROSS_FLAG = (
    "latest EPS x diluted shares grossly disagrees with net income (ADR-430)"
    " — current multiples not computed"
)


class MultiplesResult(BaseModel):
    """Current multiples and where each sits within the company's own history."""

    model_config = ConfigDict(frozen=True)

    pe_ratio: float | None
    pe_percentile: float | None
    pe_history_n: int
    ps_ratio: float | None
    ps_percentile: float | None
    ps_history_n: int
    flags: list[str]


def percentile_rank(value: float, series: Sequence[float]) -> float:
    """Fraction of ``series`` strictly below ``value``, in [0, 1]. 0 means ``value`` is the
    cheapest observation, so for a valuation multiple a low rank flags relative cheapness."""
    return sum(1 for x in series if x < value) / len(series)


def _ranked(
    current: float | None, series: Sequence[float], label: str, flags: list[str]
) -> float | None:
    """Percentile of ``current`` within ``series``; None (with a flag) when history is too thin."""
    if current is not None and not math.isfinite(current):
        raise ValueError(f"current {label} must be finite for valuation multiples")
    for ordinal, value in enumerate(series):
        if not math.isfinite(value):
            raise ValueError(
                f"historical {label}[{ordinal}] must be finite for valuation multiples"
            )
    if current is None:
        return None
    if len(series) < 2:
        flags.append(f"insufficient {label} history for a percentile")
        return None
    return percentile_rank(current, series)


def _ratio_gross(eps: float, shares: float, net_income: float) -> bool:
    rho = eps * shares / net_income
    if not math.isfinite(rho) or rho <= 0:
        return True
    return abs(math.log(rho)) > _GROSS_LOG_RATIO


def identity_gross(year: AnnualFundamentals) -> bool:
    """Whether ``year`` flags a potential EPS/shares/net-income inconsistency (ADR-430).

    Notes: gross only if still gross at both ends of EPS cent rounding. Years lacking a
    finite nonzero operand, or with |net income| < $1M, are not checkable and never gross.
    """
    eps, shares, net_income = year.eps, year.shares_diluted, year.net_income
    if eps is None or shares is None or net_income is None:
        return False
    operands = (eps, shares, net_income)
    if not all(math.isfinite(v) and v != 0 for v in operands):
        return False
    if abs(net_income) < _MIN_CHECKABLE_NET_INCOME:
        return False
    return all(
        _ratio_gross(e, shares, net_income)
        for e in (eps, eps - _EPS_HALF_CENT, eps + _EPS_HALF_CENT)
    )


def _finite_operand(value: float, label: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{label} operand must be finite for valuation multiples")
    return value


def compute_multiples(history: FundamentalsHistory, price: float) -> MultiplesResult:
    """Current P/E and P/S for ``price`` vs the latest filing, each ranked against own history."""
    latest = history.years[-1]
    flags: list[str] = []

    # --- P/E ---
    pe_ratio: float | None = None
    if latest.eps is None:
        flags.append("EPS unavailable — P/E not computed")
    elif _finite_operand(latest.eps, "current P/E EPS") <= 0:
        flags.append("non-positive EPS — P/E not meaningful")
    else:
        pe_ratio = _finite_operand(price, "current P/E price") / latest.eps
    pe_hist = [
        y.price / y.eps
        for y in history.years
        if y.price is not None
        and _finite_operand(y.price, "historical P/E price") > 0
        and y.eps is not None
        and _finite_operand(y.eps, "historical P/E EPS") > 0
        and not identity_gross(y)
    ]
    latest_gross = identity_gross(latest)
    if latest_gross:
        pe_ratio = None
    pe_percentile = _ranked(pe_ratio, pe_hist, "P/E", flags)

    # --- P/S (market cap / revenue) ---
    ps_ratio: float | None = None
    if latest.shares_diluted is None:
        flags.append("shares outstanding unavailable — P/S not computed")
    elif _finite_operand(latest.revenue, "current P/S revenue") <= 0:
        flags.append("non-positive revenue — P/S not meaningful")
    else:
        ps_ratio = (
            _finite_operand(price, "current P/S price")
            * _finite_operand(latest.shares_diluted, "current P/S shares")
            / latest.revenue
        )
    ps_hist = [
        y.price * y.shares_diluted / y.revenue
        for y in history.years
        if y.price is not None
        and _finite_operand(y.price, "historical P/S price") > 0
        and y.shares_diluted is not None
        and _finite_operand(y.shares_diluted, "historical P/S shares") > 0
        and _finite_operand(y.revenue, "historical P/S revenue") > 0
        and not identity_gross(y)
    ]
    if latest_gross:
        ps_ratio = None
        flags.append(IDENTITY_GROSS_FLAG)
    ps_percentile = _ranked(ps_ratio, ps_hist, "P/S", flags)

    return MultiplesResult(
        pe_ratio=pe_ratio,
        pe_percentile=pe_percentile,
        pe_history_n=len(pe_hist),
        ps_ratio=ps_ratio,
        ps_percentile=ps_percentile,
        ps_history_n=len(ps_hist),
        flags=flags,
    )
