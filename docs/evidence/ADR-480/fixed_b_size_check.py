"""ADR-480 §2.12's size check at M = 180 for the registered seed (454) and five others.

Synthetic data only. From backend/:
PYTHONPATH=. uv run python ../docs/evidence/ADR-480/fixed_b_size_check.py <out.json>
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from app.research.cross_sectional.fixed_b_test import (
    CALIBRATION_REPS,
    REFERENCE_DRAWS,
    fixed_b_reference,
    fixed_b_size_calibration,
)

M = 180
SEEDS = (454, 1001, 1002, 1003, 1004, 1005)


def check(seed: int) -> dict[str, object]:
    reference = fixed_b_reference(M, seed=seed)
    sizes = fixed_b_size_calibration(reference, seed=seed)
    return {
        "seed": seed,
        "critical_0.05": reference.critical(0.05),
        "critical_0.05/3": reference.critical(0.05 / 3),
        "worst_size": max(sizes.values()),
        "sizes": {f"{phi}/{innovation}": v for (phi, innovation), v in sizes.items()},
    }


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(check, SEEDS))
    out = {"m": M, "draws": REFERENCE_DRAWS, "reps": CALIBRATION_REPS, "seeds": rows}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    print([(r["seed"], r["critical_0.05"], r["worst_size"]) for r in rows])
