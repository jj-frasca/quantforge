"""FINDING-401: size, bound coverage and power of two published tests (see contract.md).

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-401/runner.py <out.json> [reps]
"""

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import numpy.typing as npt
from scipy import stats

from app.research.cross_sectional.preregistered_active_test import (
    hac_t_rows,
    newey_west_lag,
    null_active_series,
)

M = 180
ALPHA = 0.05
NU = math.floor(0.4 * M ** (2 / 3))
NW_LAG = math.ceil(1.3 * M**0.5) - 1
SHIFT = 2.49
PHIS = (0.0, 0.2, 0.4)
INNOVATIONS: tuple[str | float, ...] = ("t5", "garch", 1.0, -1.0, 2.0, -2.0)
SEED = 401
BURN = 100
CRITICAL_DRAWS = 400_000
CHUNK = 20_000

Array = npt.NDArray[np.float64]


def series(phi: float, innovation: str | float, reps: int, seed: int) -> Array:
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


def ewc_t_rows(x: Array) -> Array:
    grid = (np.arange(1, M + 1) - 0.5) / M
    basis = math.sqrt(2.0 / M) * np.cos(np.pi * np.outer(grid, np.arange(1, NU + 1)))
    lrv = ((x @ basis) ** 2).mean(axis=1)
    out: Array = x.mean(axis=1) / np.sqrt(lrv / M)
    return out


def white_noise_t(seed: int) -> Array:
    x = np.random.default_rng(seed).standard_normal((CHUNK, M))
    return hac_t_rows(x, NW_LAG)


def counts(args: tuple[float, str | float, int, int, float]) -> Array:
    phi, innovation, reps, seed, nw_critical = args
    x = series(phi, innovation, reps, seed)
    shifted = x + SHIFT / (1.0 - phi) / math.sqrt(M)
    lag = newey_west_lag(M)
    tests = (
        (ewc_t_rows(x), ewc_t_rows(shifted), float(stats.t.isf(ALPHA, NU))),
        (hac_t_rows(x, NW_LAG), hac_t_rows(shifted, NW_LAG), nw_critical),
        (
            hac_t_rows(x, lag),
            hac_t_rows(shifted, lag),
            float(stats.t.isf(ALPHA, M - 1)),
        ),
    )
    rows = [[(t > c).sum(), (t < -c).sum(), (s > c).sum()] for t, s, c in tests]
    return np.asarray(rows, dtype=np.float64)


def main() -> None:
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 100_000
    chunks = max(1, reps // CHUNK)
    size = reps // chunks
    grid = [(phi, innovation) for phi in PHIS for innovation in INNOVATIONS]
    with ProcessPoolExecutor(max_workers=6) as pool:
        null = np.concatenate(
            list(pool.map(white_noise_t, range(9_000, 9_000 + CRITICAL_DRAWS // CHUNK)))
        )
        nw_critical = float(np.quantile(np.abs(null), 1.0 - 2.0 * ALPHA))
        jobs = [
            (phi, innovation, size, SEED + 1_000 * (k + 1) + c, nw_critical)
            for k, (phi, innovation) in enumerate(grid)
            for c in range(chunks)
        ]
        results = np.asarray(list(pool.map(counts, jobs))).reshape(
            len(grid), chunks, 3, 3
        )
    rates = results.sum(axis=1) / (size * chunks)
    names = ("ewc", "nw_fixed_b", "hac_registered")
    cells = [
        {
            "phi": phi,
            "innovation": inn if isinstance(inn, str) else f"gamma skew {inn:+g}",
            **{
                name: dict(
                    zip(
                        ("size", "bound_miss", "power"),
                        map(float, rates[k, j]),
                        strict=True,
                    )
                )
                for j, name in enumerate(names)
            },
        }
        for k, (phi, inn) in enumerate(grid)
    ]
    registered = [k for k, (_, inn) in enumerate(grid) if isinstance(inn, str)]
    summary = {
        name: {
            "worst_size_registered": float(rates[registered, j, 0].max()),
            "worst_size_all": float(rates[:, j, 0].max()),
            "worst_bound_miss_all": float(rates[:, j, 1].max()),
            "mean_power_registered": float(rates[registered, j, 2].mean()),
        }
        for j, name in enumerate(names)
    }
    result = {
        "m": M,
        "reps": size * chunks,
        "nu": NU,
        "nw_lag": NW_LAG,
        "nw_critical": nw_critical,
        "summary": summary,
        "cells": cells,
    }
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(summary, indent=1), "nw critical", nw_critical)
    for c in cells:
        print(
            c["phi"],
            c["innovation"],
            *[[round(v, 4) for v in c[n].values()] for n in names],
        )


if __name__ == "__main__":
    main()
