"""FINDING-400: coverage of two bootstrap upper bounds on synthetic series (see contract.md).

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-400/runner.py <out.json> [reps]
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import numpy.typing as npt

from app.research.cross_sectional.preregistered_active_test import (
    null_active_series,
    stationary_bootstrap_t,
)

M = 180
RESAMPLES = 999
MEAN_BLOCK = 6.0
ALPHA = 0.05
PHIS = (0.0, 0.2, 0.4)
INNOVATIONS: tuple[str | float, ...] = ("t5", "garch", 1.0, -1.0, 2.0, -2.0)
SEED = 400
BURN = 100


def series(
    phi: float, innovation: str | float, reps: int, seed: int
) -> npt.NDArray[np.float64]:
    if isinstance(innovation, str):
        return null_active_series(
            m=M, phi=phi, innovation=innovation, reps=reps, seed=seed
        )
    shape = 4.0 / innovation**2
    draws = np.random.default_rng(seed).gamma(shape, size=(reps, M + BURN))
    eps = np.sign(innovation) * (draws - shape) / np.sqrt(shape)
    x = np.empty_like(eps)
    x[:, 0] = eps[:, 0]
    for i in range(1, eps.shape[1]):
        x[:, i] = phi * x[:, i - 1] + eps[:, i]
    return x[:, BURN:]


def cell(args: tuple[int, float, str | float, int]) -> dict[str, float | str]:
    k, phi, innovation, reps = args
    rows = series(phi, innovation, reps, SEED + k)
    t = np.empty(reps)
    q05 = np.empty(reps)
    q95 = np.empty(reps)
    p = np.empty(reps)
    for r, row in enumerate(rows):
        seed = SEED + 1_000_000 * (k + 1) + r
        observed, t_star = stationary_bootstrap_t(
            row, mean_block=MEAN_BLOCK, n_resamples=RESAMPLES, seed=seed
        )
        t[r] = observed.t
        q05[r], q95[r] = np.quantile(t_star, [ALPHA, 1.0 - ALPHA])
        p[r] = (1 + int((t_star >= observed.t).sum())) / (1 + RESAMPLES)
    return {
        "phi": phi,
        "innovation": innovation
        if isinstance(innovation, str)
        else f"gamma skew {innovation:+g}",
        "miss_choice9": float((t + q95 < 0.0).mean()),
        "miss_inverted": float((t - q05 < 0.0).mean()),
        "multiplier_choice9": float(q95.mean()),
        "multiplier_inverted": float(-q05.mean()),
        "test_rejection": float((p < ALPHA).mean()),
    }


def main() -> None:
    out = Path(sys.argv[1])
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 10_000
    grid = [(phi, innovation) for phi in PHIS for innovation in INNOVATIONS]
    jobs = [(k, phi, innovation, reps) for k, (phi, innovation) in enumerate(grid)]
    with ProcessPoolExecutor(max_workers=6) as pool:
        cells = list(pool.map(cell, jobs))
    result = {
        "m": M,
        "reps": reps,
        "resamples": RESAMPLES,
        "seed": SEED,
        "cells": cells,
    }
    out.write_text(json.dumps(result, indent=1) + "\n")
    for c in cells:
        print(c)


if __name__ == "__main__":
    main()
