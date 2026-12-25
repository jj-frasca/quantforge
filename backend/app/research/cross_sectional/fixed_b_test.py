"""Newey-West t-test with a long lag and fixed-b critical values, proposed for ADR-480.

Lazarus, Lewis, Stock & Watson (2018, JBES 36(4), 541-559): S = ceil(1.3 sqrt(M)), with the t compared
to its own finite-sample distribution under Gaussian white noise. FINDING-401 measured its size.
"""

import math
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from app.research.cross_sectional.preregistered_active_test import (
    INNOVATIONS,
    hac_one_sided_t,
    hac_t_rows,
    null_active_series,
)

REFERENCE_DRAWS = 400_000
CALIBRATION_REPS = 100_000
_CHUNK = 20_000
# Monthly returns are of order 1e-2; a smaller range than this is floating-point rounding.
_NO_VARIATION = 1e-12


class UndefinedTestError(ValueError):
    """The active series has no variation, so its t statistic does not exist."""


@dataclass(frozen=True)
class FixedBReference:
    """Sorted |t| under white noise. Both tails are pooled because the distribution is symmetric."""

    m: int
    lag: int
    abs_t: npt.NDArray[np.float64]

    def p(self, t: float) -> float:
        """One-sided P(T >= t)."""
        beyond = self.abs_t.size - int(np.searchsorted(self.abs_t, abs(t), side="left"))
        upper = (1 + beyond) / (2 * (1 + self.abs_t.size))
        return upper if t >= 0.0 else 1.0 - upper

    def critical(self, alpha: float) -> float:
        """The value t must exceed for p(t) < alpha."""
        rank = math.ceil(2.0 * alpha * (1 + self.abs_t.size) - 1.0)
        if not 1 <= rank <= self.abs_t.size:
            raise ValueError(f"{self.abs_t.size} draws cannot resolve alpha {alpha}")
        return float(self.abs_t[-rank])


@dataclass(frozen=True)
class FixedBResult:
    mean: float
    se: float
    t: float
    p: float


def fixed_b_lag(m: int) -> int:
    return math.ceil(1.3 * math.sqrt(m)) - 1


def fixed_b_reference(m: int, *, draws: int = REFERENCE_DRAWS, seed: int) -> FixedBReference:
    lag = fixed_b_lag(m)
    rng = np.random.default_rng(seed)
    parts = [
        hac_t_rows(rng.standard_normal((min(_CHUNK, draws - done), m)), lag)
        for done in range(0, draws, _CHUNK)
    ]
    return FixedBReference(m=m, lag=lag, abs_t=np.sort(np.abs(np.concatenate(parts))))


def fixed_b_test(values: npt.ArrayLike, reference: FixedBReference) -> FixedBResult:
    """One-sided test of H0: E[a] <= 0."""
    x = np.asarray(values, dtype=np.float64)
    if x.shape != (reference.m,):
        raise ValueError(f"active returns must have the reference's length {reference.m}")
    if np.ptp(x) <= _NO_VARIATION:
        raise UndefinedTestError("the active return has no variation")
    hac = hac_one_sided_t(x, lag=reference.lag)
    return FixedBResult(mean=hac.mean, se=hac.se, t=hac.t, p=reference.p(hac.t))


def fixed_b_size_calibration(
    reference: FixedBReference,
    *,
    phis: tuple[float, ...] = (0.0, 0.2, 0.4),
    innovations: tuple[str, ...] = INNOVATIONS,
    reps: int = CALIBRATION_REPS,
    seed: int,
    alpha: float = 0.05,
) -> dict[tuple[float, str], float]:
    """Rejection rate at ``alpha`` in each cell of ADR-454's grid."""
    critical = reference.critical(alpha)
    grid: dict[tuple[float, str], float] = {}
    for k, (phi, innovation) in enumerate((p, i) for p in phis for i in innovations):
        x = null_active_series(
            m=reference.m, phi=phi, innovation=innovation, reps=reps, seed=seed + k
        )
        grid[(phi, innovation)] = float((hac_t_rows(x, reference.lag) > critical).mean())
    return grid
