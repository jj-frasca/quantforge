"""The primary test statistics pre-registered by ADR-454 §6.

A one-sided Newey-West HAC t on monthly active returns, and the stationary block bootstrap that
replaces it if the frozen size calibration rejects it. Pure functions; nothing here reads data.
"""

import math
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
import pandas as pd
from scipy import stats


@dataclass(frozen=True)
class HacTestResult:
    mean: float
    se: float
    t: float
    p: float
    lag: int
    df: int


def newey_west_lag(n_obs: int) -> int:
    """Newey-West (1994) automatic lag floor(4 * (M/100)^(2/9))."""
    if n_obs < 1:
        raise ValueError("n_obs must be positive")
    return math.floor(4.0 * math.pow(n_obs / 100.0, 2.0 / 9.0))


def _validated(values: npt.ArrayLike) -> npt.NDArray[np.float64]:
    x = np.asarray(values, dtype=np.float64)
    if x.ndim != 1 or x.size < 2:
        raise ValueError("active returns must be a 1-D series of at least two observations")
    if not np.isfinite(x).all():
        raise ValueError("active returns must be finite")
    return x


def _hac_se(x: npt.NDArray[np.float64], lag: int) -> float:
    if np.ptp(x) == 0.0:
        raise ValueError("active returns have zero long-run variance")
    n = x.size
    e = x - x.mean()
    lrv = float(e @ e) / n
    for j in range(1, min(lag, n - 1) + 1):
        weight = 1.0 - j / (lag + 1)
        lrv += 2.0 * weight * float(e[j:] @ e[:-j]) / n
    if not lrv > 0.0:
        raise ValueError("active returns have zero long-run variance")
    return math.sqrt(lrv / n)


def hac_one_sided_t(values: npt.ArrayLike, lag: int | None = None) -> HacTestResult:
    """One-sided t of H0: E[a] <= 0 with a Bartlett-kernel HAC SE, against Student-t(M - 1)."""
    x = _validated(values)
    use_lag = newey_west_lag(x.size) if lag is None else lag
    if use_lag < 0:
        raise ValueError("lag must be nonnegative")
    se = _hac_se(x, use_lag)
    mean = float(x.mean())
    t = mean / se
    df = x.size - 1
    return HacTestResult(mean=mean, se=se, t=t, p=float(stats.t.sf(t, df)), lag=use_lag, df=df)


def stationary_bootstrap_p(
    values: npt.ArrayLike,
    *,
    mean_block: float = 6.0,
    n_resamples: int = 10_000,
    seed: int = 0,
) -> float:
    """Politis-Romano stationary bootstrap p-value for H0: E[a] <= 0.

    Resamples the CENTRED series, studentises each resample with the same HAC lag, and returns
    (1 + #{t* >= t_obs}) / (1 + B).
    """
    observed, t_star = stationary_bootstrap_t(
        values, mean_block=mean_block, n_resamples=n_resamples, seed=seed
    )
    exceed = int((t_star >= observed.t).sum())
    return (1 + exceed) / (1 + n_resamples)


def stationary_bootstrap_t(
    values: npt.ArrayLike, *, mean_block: float, n_resamples: int, seed: int
) -> tuple[HacTestResult, npt.NDArray[np.float64]]:
    """The observed HAC result and the studentised bootstrap t* of the centred series."""
    if not mean_block >= 1.0:
        raise ValueError("mean_block must be >= 1")
    if n_resamples < 1:
        raise ValueError("n_resamples must be positive")
    x = _validated(values)
    observed = hac_one_sided_t(x)
    centred = x - x.mean()
    rng = np.random.default_rng(seed)
    idx = stationary_indices(rng, n_resamples, x.size, mean_block)
    return observed, _studentised_rows(centred[idx], observed.lag)


def stationary_indices(
    rng: np.random.Generator, reps: int, n: int, mean_block: float
) -> npt.NDArray[np.int64]:
    """Politis-Romano index paths: geometric blocks (mean ``mean_block``), wrapping at n."""
    restarts = rng.random((reps, n)) < 1.0 / mean_block
    restarts[:, 0] = True
    starts = rng.integers(n, size=(reps, n))
    position = np.broadcast_to(np.arange(n), (reps, n))
    last_restart = np.maximum.accumulate(np.where(restarts, position, 0), axis=1)
    block_start = np.take_along_axis(starts, last_restart, axis=1)
    idx: npt.NDArray[np.int64] = (block_start + position - last_restart) % n
    return idx


def _studentised_rows(x: npt.NDArray[np.float64], lag: int) -> npt.NDArray[np.float64]:
    """Row-wise HAC t; a constant row (zero variance) scores 0."""
    n = x.shape[1]
    e = x - x.mean(axis=1, keepdims=True)
    lrv = (e * e).sum(axis=1) / n
    for j in range(1, min(lag, n - 1) + 1):
        lrv += 2.0 * (1.0 - j / (lag + 1)) * (e[:, j:] * e[:, :-j]).sum(axis=1) / n
    se = np.sqrt(np.maximum(lrv, 0.0) / n)
    t: npt.NDArray[np.float64] = np.divide(
        x.mean(axis=1), se, out=np.zeros(x.shape[0]), where=se > 0.0
    )
    return t


def monthly_active_returns(
    book: pd.Series, benchmark: pd.Series, sessions: pd.DatetimeIndex
) -> pd.Series:
    """Compound each leg's daily net returns within calendar months and difference them.

    A month is kept only if every session of that month in ``sessions`` is present (ADR-454 §6
    drops partial first and last months).
    """
    if not book.index.equals(benchmark.index):
        raise ValueError("book and benchmark must share one daily index")
    if not book.index.isin(sessions).all():
        raise ValueError("daily returns must fall on supplied sessions")
    if not (np.isfinite(book).all() and np.isfinite(benchmark).all()):
        raise ValueError("daily returns must be finite")
    month = book.index.to_period("M")
    expected = pd.Series(1, index=sessions).groupby(sessions.to_period("M")).size()
    present = pd.Series(1, index=book.index).groupby(month).size()
    complete = present[present == expected.reindex(present.index)].index
    book_m = (1.0 + book).groupby(month).prod() - 1.0
    bench_m = (1.0 + benchmark).groupby(month).prod() - 1.0
    active = (book_m - bench_m).loc[complete]
    active.index = active.index.to_timestamp()
    return active


INNOVATIONS = ("t5", "garch")


def null_active_series(
    *, m: int, phi: float, innovation: str, reps: int, seed: int
) -> npt.NDArray[np.float64]:
    """Zero-mean AR(1) active returns for ADR-454's size calibration (reps x m, unit scale).

    Innovations are Student-t(5) scaled to unit variance, or GARCH(1,1) with alpha=0.10,
    beta=0.85 and Gaussian shocks at unit unconditional variance. A 100-step burn-in is dropped.
    """
    if innovation not in INNOVATIONS:
        raise ValueError(f"unknown innovation {innovation!r}")
    if not -1.0 < phi < 1.0:
        raise ValueError("phi must be in (-1, 1)")
    burn = 100
    n = m + burn
    rng = np.random.default_rng(seed)
    if innovation == "t5":
        eps = rng.standard_t(5, size=(reps, n)) / math.sqrt(5.0 / 3.0)
    else:
        alpha, beta = 0.10, 0.85
        omega = 1.0 - alpha - beta
        z = rng.standard_normal((reps, n))
        eps = np.empty((reps, n))
        var = np.full(reps, 1.0)
        for i in range(n):
            eps[:, i] = np.sqrt(var) * z[:, i]
            var = omega + alpha * eps[:, i] ** 2 + beta * var
    x = np.empty((reps, n))
    x[:, 0] = eps[:, 0]
    for i in range(1, n):
        x[:, i] = phi * x[:, i - 1] + eps[:, i]
    out: npt.NDArray[np.float64] = x[:, burn:]
    return out


def hac_t_rows(x: npt.NDArray[np.float64], lag: int) -> npt.NDArray[np.float64]:
    """Row-wise HAC t statistics; identical arithmetic to ``hac_one_sided_t``."""
    return _studentised_rows(x, lag)


def hac_size_calibration(
    *,
    m: int,
    phis: tuple[float, ...] = (0.0, 0.2, 0.4),
    innovations: tuple[str, ...] = INNOVATIONS,
    reps: int = 10_000,
    seed: int = 0,
    alpha: float = 0.05,
) -> dict[tuple[float, str], float]:
    """Empirical rejection rate of the one-sided HAC t at ``alpha`` per (phi, innovation) cell."""
    lag = newey_west_lag(m)
    critical = float(stats.t.isf(alpha, m - 1))
    grid: dict[tuple[float, str], float] = {}
    for k, (phi, innovation) in enumerate((p, i) for p in phis for i in innovations):
        x = null_active_series(m=m, phi=phi, innovation=innovation, reps=reps, seed=seed + k)
        grid[(phi, innovation)] = float((hac_t_rows(x, lag) > critical).mean())
    return grid


def bootstrap_size_calibration(
    *,
    m: int,
    phis: tuple[float, ...] = (0.0, 0.2, 0.4),
    innovations: tuple[str, ...] = INNOVATIONS,
    reps: int = 10_000,
    seed: int = 0,
    mean_block: float = 6.0,
    alpha: float = 0.05,
) -> dict[tuple[float, str], float]:
    """Size of the studentised stationary bootstrap by the warp-speed method.

    Giacomini, Politis & White (2013): one bootstrap resample per Monte Carlo replicate; the
    bootstrap critical value is the (1 - alpha) quantile of all replicates' t*, and the size is the
    share of observed t above it. Avoids reps x resamples cost.
    """
    lag = newey_west_lag(m)
    grid: dict[tuple[float, str], float] = {}
    for k, (phi, innovation) in enumerate((p, i) for p in phis for i in innovations):
        x = null_active_series(m=m, phi=phi, innovation=innovation, reps=reps, seed=seed + k)
        observed = _studentised_rows(x, lag)
        rng = np.random.default_rng(seed + 10_000 + k)
        idx = stationary_indices(rng, reps, m, mean_block)
        centred = x - x.mean(axis=1, keepdims=True)
        t_star = _studentised_rows(np.take_along_axis(centred, idx, axis=1), lag)
        critical = float(np.quantile(t_star, 1.0 - alpha))
        grid[(phi, innovation)] = float((observed > critical).mean())
    return grid
