"""Long-only cross-sectional weighting and portfolio realization (ADR-452).

Why this is a separate module rather than a `weighting` parameter on `panel`/`engine`:
ADR-442's sealed second prospective cohort pins a `policy-manifest.json` of 24 source-file hashes
(seal commit ``9ccb8085``), and both ``panel.py`` and ``engine.py`` are in it. That seal is the
proof that the prospective study's evaluation code was frozen before any outcome was observed, so
editing either file silently invalidates the study. The parameterized version was written, went
green in isolation, and was reverted when the full gate surfaced
``source policy hash mismatch: backend/app/research/cross_sectional/engine.py``.

The duplication here is a deliberate, temporary cost. **When the ADR-442 cohort completes and its
seal is released, this module should be folded back into ``panel.py``/``engine.py`` behind a single
``weighting`` parameter** — ADR-452 records that as a known follow-up.

What this exists for (FINDING-378): ``GraduationGate`` compares the holdout against the
**equal-weight long-only universe** (ADR-024's "why not just hold it?"), but the only weighting
reachable from the graduating path was dollar-neutral. Asking a market-neutral book to out-Sharpe
long-only equity pits a hedged return stream against one collecting the equity risk premium;
FINDING-378 measured how often that comparison can pass (outcome kept out of code; see the
finding, unless you are a blind step-2 author). ADR-024's benchmark asks the right economic
question, so this adds the construction that can answer it.
"""

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype

from app.research.cross_sectional.engine import _is_finite_native_scalar, asset_returns


def long_only_weights(signals: pd.DataFrame, quantile: float = 0.2) -> pd.DataFrame:
    """Turn a (dates x symbols) signal panel into fully-invested long-only target weights.

    Matches ``panel.long_short_weights`` in domain, NaN handling, tie handling
    (``rank(method="first")``), the per-DATE ``k = max(1, int(quantile * n_valid))`` floor, and
    determinism for a fixed ordered panel — except there is no short leg. The top ``quantile``
    fraction share a single +1 long leg, so weights sum to 1.0 on any date with at least one valid
    name and 0.0 (flat) on a date with none.

    Notes:
        Unlike the dollar-neutral ranker, a single valid name suffices: there is no second leg to
        form, so that function's ``n_valid >= 2`` flat-trade rule does not apply here.
    """
    if not 0.0 < quantile <= 0.5:
        raise ValueError("quantile must be in (0, 0.5]")
    if signals.isin([np.inf, -np.inf]).any().any():
        raise ValueError("cross-sectional signals must not contain infinite scores")

    # Mirrors long_short_weights: avoid narrowing wide floats or promoting mixed native integer
    # scores to float, either of which would change which names tie and therefore which are held.
    rank_input = signals
    native_kinds = {
        dtype.kind if isinstance(dtype, np.dtype) else "extension" for dtype in signals.dtypes
    }
    mixed_native = native_kinds <= {"b", "i", "u", "f"} and (
        {"i", "f"} <= native_kinds or {"u", "f"} <= native_kinds or {"i", "u"} <= native_kinds
    )
    if mixed_native or any(
        isinstance(dtype, np.dtype)
        and dtype.kind == "f"
        and dtype.itemsize > np.dtype(float).itemsize
        for dtype in signals.dtypes
    ):
        rank_input = signals.astype(object)

    ranked = rank_input.rank(axis=1, method="first")  # 1 = lowest signal; NaN stays NaN
    n_valid = signals.notna().sum(axis=1)
    k = np.maximum(1, (quantile * n_valid).astype(int))

    # Comparisons against NaN ranks are False, which keeps unscorable names out of the leg.
    longs = ranked.gt(n_valid - k, axis=0).astype(float)
    weights = longs.div(k, axis=0)
    return weights.where(n_valid >= 1, 0.0, axis=0)


def long_only_portfolio_returns(
    signals: pd.DataFrame,
    prices: pd.DataFrame,
    *,
    quantile: float = 0.2,
    cost_rate: float = 0.001,
) -> pd.Series:
    """Realize a long-only cross-sectional portfolio return series (ADR-452).

    Reproduces ``engine.portfolio_returns``' contract exactly — ``weights.shift(1) *
    asset_returns`` so yesterday's book earns today's return, ``|Delta weights|`` turnover charged
    at ``cost_rate``, and the same finiteness refusals — differing only in the weighting applied.
    ``asset_returns`` is imported from the sealed engine rather than reimplemented, so the one
    piece of arithmetic that must not diverge between the two constructions cannot.

    Notes:
        A long-only book carries roughly half the gross exposure of the dollar-neutral one, so its
        turnover and therefore its cost drag genuinely differ. That is a real economic difference
        the shared accounting handles; it is not special-cased.
    """
    if cost_rate < 0:
        raise ValueError("cost_rate must be >= 0")
    if not _is_finite_native_scalar(cost_rate):
        raise ValueError("cost_rate must be finite")
    if not signals.columns.isin(prices.columns).all():
        raise ValueError("cross-sectional signal names must have price columns")

    weights = (
        long_only_weights(signals, quantile)
        .reindex(index=prices.index, columns=prices.columns)
        .fillna(0.0)
    )
    rets = asset_returns(prices)
    try:
        gross = (weights.shift(1).fillna(0.0) * rets).sum(axis=1)
        turnover = weights.diff().abs().fillna(weights.abs()).sum(axis=1)
        net = gross - turnover * cost_rate
    except (OverflowError, FloatingPointError) as exc:
        raise ValueError("cross-sectional portfolio returns must be finite") from exc
    finite = (
        np.isfinite(net).all()
        if is_numeric_dtype(net.dtype)
        else net.map(_is_finite_native_scalar).all()
    )
    if not finite:
        raise ValueError("cross-sectional portfolio returns must be finite")
    return net
