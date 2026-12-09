# FINDING-379: at N = 1 the coded gate conditions are not a 5 % test, under either construction

- **Date:** 2026-12-09
- **Status:** A calibration with a frozen protocol (`docs/evidence/FINDING-379/contract.md`, commit
  `c6fa4dad0`). Synthetic data only. Adds no trial. It has no decision rule. It is an input for
  FINDING-376's step 2, which must choose a gate reading with a known size.
- **Evidence:** `docs/evidence/FINDING-379/result.json`. The lineage block records git HEAD
  `c6fa4dad0`, runner SHA-256 `9df0d235…5186` and contract SHA-256 `af2eaf1d…6a57`; both match
  the frozen files. numpy 2.5.4, pandas 3.0.6, scipy 1.18.1. Run once, 1,963 s.
- **Related:** FINDING-376, ADR-024, ADR-046, ADR-452, ADR-448

## Result

**Primary cell (N = 100 names, market Sharpe 0.4, static random score), long-only top quintile:
null pass rate p = 0.313, 95 % CI [0.284, 0.343]. Class: `NOT_A_TEST`.** Every cell with positive
market drift is also `NOT_A_TEST` (none falls in another class). The two zero-drift cells per size
are `OVERSIZED` (0.08–0.14).

"Pass" means all three gate conditions that can be evaluated at N = 1: in-sample Sharpe > 0 (the
DSR margin with no haircut), holdout Sharpe > 0, and holdout Sharpe > the equal-weight universe's
holdout Sharpe. On data where the score is independent of every return, a single frozen rule
passes them about a third of the time.

| N | market SR | score | reps | long-only pass [95 % CI] | LO `bh_ok` given the other two | LO holdout SR − EW SR | dollar-neutral pass |
|---|---|---|---|---|---|---|---|
| 100 | 0.0 | static | 400 | 0.138 [0.105, 0.175] | 0.573 (n = 96) | −0.011 ± 0.011 | 0.180 |
| 100 | 0.0 | quarterly | 400 | 0.125 [0.094, 0.161] | 0.532 (n = 94) | −0.048 ± 0.011 | 0.090 |
| **100** | **0.4** | **static** | **1000** | **0.313 [0.284, 0.343]** | **0.529 (n = 592)** | **−0.010 ± 0.007** | **0.149** |
| 100 | 0.4 | quarterly | 400 | 0.225 [0.185, 0.269] | 0.404 (n = 223) | −0.064 ± 0.011 | 0.075 |
| 100 | 0.8 | static | 400 | 0.335 [0.289, 0.384] | 0.405 (n = 331) | −0.050 ± 0.010 | 0.080 |
| 100 | 0.8 | quarterly | 400 | 0.302 [0.258, 0.350] | 0.358 (n = 338) | −0.083 ± 0.011 | 0.048 |
| 400 | 0.0 | static | 400 | 0.128 [0.096, 0.164] | 0.520 (n = 98) | −0.004 ± 0.005 | 0.165 |
| 400 | 0.0 | quarterly | 400 | 0.083 [0.057, 0.114] | 0.359 (n = 92) | −0.038 ± 0.006 | 0.050 |
| 400 | 0.4 | static | 400 | 0.273 [0.229, 0.319] | 0.489 (n = 223) | −0.015 ± 0.005 | 0.142 |
| 400 | 0.4 | quarterly | 400 | 0.210 [0.171, 0.253] | 0.351 (n = 239) | −0.041 ± 0.006 | 0.040 |
| 400 | 0.8 | static | 400 | 0.390 [0.342, 0.440] | 0.457 (n = 341) | −0.017 ± 0.006 | 0.085 |
| 400 | 0.8 | quarterly | 400 | 0.268 [0.225, 0.314] | 0.317 (n = 338) | −0.053 ± 0.006 | 0.025 |

"±" is one standard error across replicates. Full component rates and CIs are in `result.json`.

## Reading

1. **The N = 1 reading is three sign tests, so neither construction is size-controlled.** With no
   drift each condition is roughly a coin flip, and their conjunction passes about 1 in 8
   (0.05–0.18 across both constructions and score kinds; 0.13–0.18 with a static score). That
   baseline is above 5 % in every zero-drift cell except dollar-neutral at N = 400 with
   quarterly redraws (0.050). It has nothing to do with long-only.
2. **Market drift makes long-only worse.** A no-signal long-only book carries the universe's beta,
   so its in-sample and holdout Sharpes are positive whenever the market's are. The first two
   conditions then pass almost for free, and the whole reading collapses to `bh_ok`. That is
   close to a coin flip (0.53 in the primary cell, given the other two), so p rises to about 0.3.
   For the dollar-neutral book, drift has the opposite effect: it raises the EW benchmark that a
   zero-beta book must beat, so its null pass rate falls with drift (0.149 → 0.080 at N = 100).
3. **Turnover cost is visible.** Quarterly redraws cost 10 bp per unit of turnover and push the
   excess more negative (for example −0.064 vs −0.010 in the primary row). That lowers `bh_ok`. A
   static snapshot pays almost nothing.
4. **The idiosyncratic-variance asymmetry the review flagged is small here.** A random static
   quintile's holdout excess over EW is −0.010 ± 0.007 at N = 100 and −0.015 ± 0.005 at N = 400.
   The real bias against long-only is turnover, not concentration.

## What this means for step 2

Any N = 1 pre-registration that reads the coded gate conditions as its test would have a null
pass rate that depends on the construction, the drift and the turnover: 0.08–0.39 long-only,
0.025–0.18 dollar-neutral, across these cells. It is not a fixed size that could be quoted. A pass under that reading is
weak evidence. Step 2 has to state a test with a known size: for example a one-sided test of the
holdout excess over the equal-weight benchmark at a stated α (FINDING-370/ADR-448 use a sign-flip
test on excess for this reason), or the deflated-Sharpe probability rather than the margin. It
should keep the gate conditions as necessary conditions as well. Which test, and which
construction, are step 2's choices. This finding only says the coded conditions on their own do
not supply the size.

None of this is a threshold change, and it does not license one. At large N the DSR haircut
dominates and this calibration says nothing about it.

## Limits (stated in the contract before the run)

One Gaussian market factor. No fat tails, no volatility clustering, no sector structure, no
survivorship. Correlated idiosyncratic risk in real cross-sections would make a quintile less
diversified than here. PBO and parameter stability were not evaluated: they are undefined for a
single config, and step 2 must say how it handles them.
