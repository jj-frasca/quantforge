"""FINDING-644: how long a paper book must run. Made-up returns only; no data is read.

From backend/: uv run python ../docs/evidence/FINDING-644/how_long.py
"""

from math import sqrt
from statistics import NormalDist

import numpy as np

RUNS, YEARS, WARMUP = 40_000, 10, 12
LIMIT = NormalDist().inv_cdf(0.95)
GAPS = (4.0, 6.0, 10.0)


def monthly(edge: float, gap: float, seed: int, fat: bool = False) -> np.ndarray:
    """Runs x months of made-up results against the index, in points; edge and gap are per year."""
    rng = np.random.default_rng(seed)
    shape = (RUNS, YEARS * 12)
    noise = (
        rng.standard_t(5, shape) / sqrt(5 / 3) if fat else rng.standard_normal(shape)
    )
    return edge / 12 + noise * gap / sqrt(12)


def t_values(x: np.ndarray) -> np.ndarray:
    n = np.arange(1, x.shape[1] + 1)
    mean = x.cumsum(axis=1) / n
    var = (x**2).cumsum(axis=1) / n - mean**2
    with np.errstate(divide="ignore", invalid="ignore"):
        return mean / np.sqrt(var / (n - 1))


def ever(t: np.ndarray, limit: float, step: int, years: int) -> float:
    looks = t[:, WARMUP - 1 : years * 12 : step]
    return float((looks > limit).any(axis=1).mean())


def main() -> None:
    need = NormalDist().inv_cdf(0.95) + NormalDist().inv_cdf(0.80)
    print("years for an 80 % chance, one normal one-sided check, gap known")
    for edge in (1.0, 2.0, 4.0, 6.0):
        print(f"  edge {edge}:", [round((need * gap / edge) ** 2, 1) for gap in GAPS])

    for fat in (False, True):
        t = t_values(monthly(0.0, 6.0, 644, fat))
        print(
            "false winners with no edge, fat tails"
            if fat
            else "false winners with no edge"
        )
        for step, name in ((1, "monthly"), (12, "yearly")):
            shares = [round(100 * ever(t, LIMIT, step, y), 1) for y in (1, 3, 5, 10)]
            print(f"  {name} checks, after 1, 3, 5, 10 years:", shares)
            highest = np.nanmax(t[:, WARMUP - 1 :: step], axis=1)
            print(
                f"  {name} limit that keeps 5 % over 10 years:",
                round(np.quantile(highest, 0.95), 2),
            )

    print(
        "real edges found by yearly checks at a limit of 2.4, after 3, 5, 10 years, gap 6"
    )
    for edge in (2.0, 4.0, 6.0):
        t = t_values(monthly(edge, 6.0, 646))
        print(f"  edge {edge}:", [round(100 * ever(t, 2.4, 12, y)) for y in (3, 5, 10)])

    fresh = t_values(monthly(0.0, 6.0, 20261231))
    print("same limits on a fresh seed, false winners in 10 years, %")
    for step, name, limit in ((1, "monthly", 2.65), (12, "yearly", 2.4)):
        share = 100 * ever(fresh, limit, step, 10)
        error = sqrt(share * (100 - share) / RUNS)
        print(f"  {name} at {limit}: {share:.2f}, standard error {error:.2f}")

    # Here each month's figure is the change of book value divided by index value, a separate toy model.
    print("share stopped within 5 years by a fall of book value relative to the index")
    for edge in (-4.0, 0.0, 4.0):
        for gap in GAPS:
            path = np.cumprod(1 + monthly(edge, gap, 645)[:, :60] / 100, axis=1)
            low = path.min(axis=1)
            row = [
                round(100 * float((low < 1 - s).mean()), 1) for s in (0.10, 0.15, 0.20)
            ]
            print(f"  edge {edge}, gap {gap}: stop at 10, 15, 20 %:", row)

    print("chance of being ahead of the index after 1, 3, 5 years")
    for edge in (0.0, 2.0, 4.0):
        row = [round(100 * NormalDist().cdf(edge * sqrt(y) / 6.0)) for y in (1, 3, 5)]
        print(f"  edge {edge}, gap 6:", row)


if __name__ == "__main__":
    main()
