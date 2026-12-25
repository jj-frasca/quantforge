# FINDING-400: The upper bound misses too often, and the bootstrap's size check passed on a lucky seed

2026-12-23 UTC. For the outside method reviewer, before any ADR-480 freeze. Synthetic data only.

Two results, both about the bootstrap branch ADR-480 would take at its 180 months. The HAC branch
is rejected there (largest size 0.0778 against a limit of 0.06), so the bootstrap decides everything.

1. **Upper bound.** ADR-454 choice 9 falls below the true mean up to 9.3 % of the time instead of 5 %.
   The inverted bound from FINDING-399 misses at most 6.5 %. Use the inverted one.
2. **Test size.** The registered size check passes at seed 454 (largest cell 0.0551). It passes on only 14
   of 40 other seeds. A full double loop on the same seed-454 series gives 0.0652, above the 0.06 limit.

Neither result changes a method, threshold or frozen file. No market data were read.

## 1. Which upper bound

180 months, 10,000 series per cell, 999 resamples each, using the product's own bootstrap function.
The columns give how often each bound falls below the true mean (nominal 0.05, standard error about
0.002). The rule for reading them was fixed in the
[contract](../evidence/FINDING-400/contract.md) before the full run.

| Innovation | Choice 9, φ = 0 / 0.2 / 0.4 | Inverted, φ = 0 / 0.2 / 0.4 |
|---|---|---|
| t(5) | 0.054 / 0.055 / 0.058 | 0.059 / 0.060 / 0.065 |
| GARCH | 0.051 / 0.055 / 0.053 | 0.055 / 0.059 / 0.059 |
| skew +1 | 0.075 / 0.077 / 0.075 | 0.059 / 0.062 / 0.061 |
| skew −1 | 0.040 / 0.043 / 0.050 | 0.053 / 0.057 / 0.063 |
| skew +2 | 0.087 / 0.088 / 0.093 | 0.055 / 0.060 / 0.062 |
| skew −2 | 0.032 / 0.033 / 0.036 | 0.058 / 0.058 / 0.062 |

- With positive skew, choice 9 is too low: it would understate how large a premium remains plausible.
  With negative skew it is wider than needed.
- The inverted bound stays between 0.053 and 0.065 whatever the skew.
- Neither is at or below 0.06 in every cell. Under the contract, the inverted bound is recommended
  because its worst case is smaller, and its 95 % label needs the measured rate beside it.
- On the six registered cells choice 9 looks slightly better. They have symmetric innovations, so
  they could not reveal the problem.

## 2. The size check depends on the seed

This part is post hoc. The first run's rejection rates reached 0.069, so the registered series were
checked directly (`size_check.py`). ADR-454 choice 1 uses the warp-speed shortcut, one resample per
series, on the ground that a 10,000 × 10,000 double loop is not computable. A loop with 999 resamples
is computable: six cells take a few minutes.

| φ, innovation | Warp-speed, seed 454 | Double loop, same series | Warp-speed, 40 other seeds: mean (SD) |
|---|---:|---:|---:|
| 0, t(5) | 0.0503 | 0.0587 | 0.0537 (0.0037) |
| 0, GARCH | 0.0551 | 0.0560 | 0.0533 (0.0035) |
| 0.2, t(5) | 0.0546 | 0.0582 | 0.0556 (0.0031) |
| 0.2, GARCH | 0.0551 | 0.0605 | 0.0547 (0.0038) |
| 0.4, t(5) | 0.0547 | **0.0652** | 0.0585 (0.0034) |
| 0.4, GARCH | 0.0539 | 0.0578 | 0.0581 (0.0031) |

- All six cells must be at or below 0.06, so noise of 0.003 to 0.004 per cell fails most grids.
- The two double-loop runs disagree on which φ = 0.4 cell is worst (GARCH 0.0693 in the first run,
  t(5) 0.0652 here), but both exceed 0.06. The excess is small. The true worst size looks like
  0.06 to 0.07.
- Seed 454 was fixed in advance, so nobody chose it for passing. But "size ≤ 0.06 by calibration" would
  claim more than the evidence supports.

## What the reviewer needs to decide

1. **Bound:** replace choice 9 with `12 × (mean − q05 × SE)` on the bootstrap branch, and keep the original
   and the reason on record. Recommended.
2. **Size:** let the double loop decide the branch instead of warp-speed. Recommended, although on this
   evidence it would return `NOT_RUN_SIZE`, and ADR-480 would then need a test with better size before
   it could run. The 0.06 limit should not be raised to avoid that.

Both must be settled before the freeze. Neither can be settled after returns are seen.

## Limits

Skewness of 1 and 2 is an assumption, not an estimate from any return. The runs use 999 resamples,
and the real run would use 10,000. A 60-series smoke run printed three cells after the contract was
written and before the full run. Results: [`result.json`](../evidence/FINDING-400/result.json) and
[`size_check.json`](../evidence/FINDING-400/size_check.json).
