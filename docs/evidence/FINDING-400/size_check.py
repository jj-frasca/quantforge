"""Post hoc check: registered warp-speed size against the double loop on the SAME seed-454 series.

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-400/size_check.py <out.json> [reps]
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from app.research.cross_sectional.preregistered_active_test import (
    INNOVATIONS,
    bootstrap_size_calibration,
    null_active_series,
    stationary_bootstrap_p,
)

M = 180
SEED = 454
RESAMPLES = 999
WARP_SEEDS = 40
CELLS = [(phi, innovation) for phi in (0.0, 0.2, 0.4) for innovation in INNOVATIONS]


def double_loop(args: tuple[int, int]) -> float:
    k, reps = args
    phi, innovation = CELLS[k]
    rows = null_active_series(
        m=M, phi=phi, innovation=innovation, reps=reps, seed=SEED + k
    )
    p = [
        stationary_bootstrap_p(row, n_resamples=RESAMPLES, seed=1_000_000 * (k + 1) + r)
        for r, row in enumerate(rows)
    ]
    return float((np.asarray(p) < 0.05).mean())


def main() -> None:
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 10_000
    registered = bootstrap_size_calibration(m=M, reps=reps, seed=SEED)
    other = [
        bootstrap_size_calibration(m=M, reps=reps, seed=1000 * (s + 1))
        for s in range(WARP_SEEDS)
    ]
    with ProcessPoolExecutor(max_workers=6) as pool:
        full = list(pool.map(double_loop, [(k, reps) for k in range(len(CELLS))]))
    cells = [
        {
            "phi": phi,
            "innovation": innovation,
            "warp_speed_seed_454": registered[(phi, innovation)],
            "double_loop_same_series": size,
            "warp_speed_other_seeds_mean": float(
                np.mean([g[(phi, innovation)] for g in other])
            ),
            "warp_speed_other_seeds_sd": float(
                np.std([g[(phi, innovation)] for g in other], ddof=1)
            ),
        }
        for (phi, innovation), size in zip(CELLS, full, strict=True)
    ]
    result = {
        "m": M,
        "reps": reps,
        "resamples": RESAMPLES,
        "warp_speed_grids_passing_0.06": sum(max(g.values()) <= 0.06 for g in other),
        "warp_speed_grids": WARP_SEEDS,
        "cells": cells,
    }
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
