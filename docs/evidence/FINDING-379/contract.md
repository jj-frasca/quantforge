# FINDING-379 protocol: null pass rate of the N=1 cross-sectional gate reading, by construction

Frozen and committed before the runner is executed, in autonomous Claude session #381 on
2026-12-09. Research-expert pre-run review: APPROVE WITH CHANGES. All 5 required changes were
applied (MinTRL wording, `bh_ok` asymmetry disclosure, cell-disagreement rule, lineage,
fail-fast refusal), plus optional items 6, 7, 9, 10 and 11. Item 8 (an in-evidence prefix check)
was skipped: the reviewer confirmed by smoke check that the full-panel slice equals the search's
in-sample realization for both constructions. Runner: `runner.py` beside this file. Synthetic data only. No pool, cohort, vendor
or real price is read. Adds no trial.

## Question

FINDING-376 established that at N = 1 (one hypothesis frozen before any outcome) MinTRL charges
nothing and the DSR margin equals the observed Sharpe. The defence then rests on the remaining
gate conditions. ADR-452 made a **long-only** top-quantile book reachable from the graduating
path (`run_cross_sectional_search(..., weighting="long_only")`). A long-only book with **no
signal at all** still earns the universe's market drift, so its in-sample Sharpe is positive
whenever the market's is. The question:

**On data with no cross-sectional signal by construction, how often does a single frozen
long-only top-quintile rule pass the gate conditions that are evaluable at N = 1?** The same
number for the coded dollar-neutral construction is reported as a control.

This is a calibration of the instrument (its size under a null), not a test of any rule. It is
meant as an input to whoever writes FINDING-376's step 2, which must state a gate reading with a
known size. It does not choose that reading.

**Author exposure, disclosed.** The author has seen FINDING-377/378 outcomes (contaminated for
step 2; see `.claude/context/validation-methodology.md` "Author blindness"). Nothing here uses
them: no published factor data and no real prices are involved, and the design parameters below
are generic textbook magnitudes. This finding's commit subject and its summary must carry no
outcome numbers while step 2 is pending.

## Data-generating process (null: score independent of future returns)

- Daily simple returns for `N` names over `T = 2520` business days (10 years):
  `r_it = beta_i · m_t + e_it`, with `m_t ~ N(S_m · 0.16 / 252, 0.16 / sqrt(252))` (market
  annual vol 16 %, annual Sharpe `S_m`), `beta_i ~ N(1, 0.3)` clipped to [0.3, 2.0], and
  `e_it ~ N(0, 0.25 / sqrt(252))` (idiosyncratic annual vol 25 %), all independent.
  Prices are `100 · cumprod(1 + r)`.
- Score: `static` = one N(0,1) draw per name held constant over the whole panel (the shape of a
  static fundamental snapshot); `quarterly` = redrawn every 63 bars (quarterly rebalance with
  turnover). Either way the score is independent of all returns.
- Book: top quintile (`quantile = 0.2`), cost 10 bp per unit turnover (engine default), via the
  project's own `long_only_portfolio_returns` and `engine.portfolio_returns` (dollar-neutral).
- Split: `split_panel_holdout` defaults (last 20 %, so 504 holdout bars).

## Gate conditions evaluated (N = 1, default `GateConfig`)

- `dsr_ok`: in-sample Sharpe > 0 (`deflated_sharpe(n_trials=1)` equals the observed Sharpe;
  `dsr_min = 0`).
- `holdout_ok`: holdout Sharpe > 0 (`holdout_sharpe_min = 0`).
- `bh_ok`: holdout Sharpe > equal-weight universe holdout Sharpe (`require_beat_buy_and_hold`).
- `pass` = all three. **Not evaluated:** PBO and parameter stability (undefined for a single
  config; the search requires ≥ 2 configs per family, and step 2 must say how it handles that);
  MinTRL, which at N = 1 is redundant with `dsr_ok` (`minbtl_years` is 0 for a positive Sharpe
  and infinite for Sharpe ≤ 0). Sharpe is `metrics.sharpe_ratio`
  (annualised, rf = 0), exactly as the gate uses it.

## Cells and replicates

`N ∈ {100, 400}` × `S_m ∈ {0.0, 0.4, 0.8}` × score `∈ {static, quarterly}` = 12 cells.
**Primary cell: N = 100, S_m = 0.4, static** — 1,000 replicates. Others: 400 replicates each.
One `numpy.random.default_rng(20261209)` stream, cells run in the listed order.

## Primary statistic and classes (pre-stated)

`p` = fraction of primary-cell replicates where the **long-only** book has `pass = True`.
Clopper-Pearson 95 % intervals are reported for every rate.

- `SIZE_OK`: `p ≤ 0.05` — the N = 1 long-only reading behaves like a conventional 5 % test.
- `OVERSIZED`: `0.05 < p ≤ 0.20`.
- `NOT_A_TEST`: `p > 0.20` — a pass carries little evidence against a no-signal rule.

The verdict is the class of the primary point estimate. The long-only class of EVERY cell is
also reported, and the result lists every cell with `S_m > 0` whose class differs from the
primary's; the finding must state that list, so no cell can be picked after the run.
Descriptive outputs per cell and construction: every component rate; the rate of `bh_ok` among
replicates where `dsr_ok` and `holdout_ok` hold (the part a step-2 excess test would replace);
mean in-sample and holdout Sharpe; and mean holdout Sharpe minus EW holdout Sharpe with its
standard error. `result.json` records git HEAD, the sha256 of this file and the runner, and the
numpy/pandas/scipy versions.

## What the result can and cannot say

- It speaks only to the N = 1 reading of the coded gate conditions on this null. It is not a
  claim about any real factor, about power, or about how the gate behaves at large N (where the
  DSR haircut dominates).
- Proxy limits, stated before the run: one Gaussian market factor, no fat tails, no volatility
  clustering, no sector structure, no survivorship or delisting. Real cross-sections have
  correlated idiosyncratic risk, which makes a quintile less diversified and probably lowers
  `bh_ok` somewhat. The beta dispersion (sd 0.3) matters: a random quintile's average beta
  varies, and with positive drift a high-beta draw tends to beat EW.
- `bh_ok` is not a fair coin here. A random quintile has the universe's expected beta and return,
  but holds a fifth of the names, so it carries more idiosyncratic variance and a lower expected
  Sharpe than EW. That biases `bh_ok` against long-only by an amount that depends on `IDIO_VOL`
  and `N`, so `p` depends on those design choices. The N = 400 cells and the excess-Sharpe mean
  show the size of this effect.
- A large `p` does not mean long-only is the wrong construction. It means the long-only gate
  reading needs a size-controlled excess-over-benchmark test (as ADR-448 does for its cohort
  series) if a pass is to count as evidence. Choosing that test is step 2's job.

## Execution

Once, from `backend/`: `PYTHONPATH=. uv run python ../docs/evidence/FINDING-379/runner.py
../docs/evidence/FINDING-379/result.json` (the output path is refused if it exists and opened exclusively; never rerun). Expected
runtime about 30 minutes (0.2 s per replicate at N = 100, 0.6 s at N = 400).
