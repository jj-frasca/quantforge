# FINDING-374 protocol: power of the ADR-448 series at historical large-cap premium sizes

This protocol is frozen and committed before any data for this study is fetched, in autonomous
Claude session #378 on 2026-12-08. The runner is `runner.py` beside this file. The research-expert
pre-run review was APPROVE WITH CHANGES; all 4 required changes were applied, plus optional items
1–4, 8 and 9 (see "Review" at the end).

## Question

ADR-448's power statement rests on an assumption: a cohort-to-cohort σ of 2.5–3% per quarter,
which gives an 80%-power detectable mean excess of about 2.5–3%. No one has measured either the
σ or the size of a historical premium for a portfolio like ADR-448's (long-only top fifth of a
large-cap universe minus that universe's equal weight, held one quarter).

1. **Verdict question.** If the 2027–28 premium looks like the post-2000 large-cap
   quality-value tilt in public data, how likely is ADR-448's aggregate test to PASS at n = 8?
2. **Descriptive.** The measured σ, the mean, the detectable effect at 80% power, the same numbers
   over the full 1963+ history and for each leg alone, and how often contiguous historical runs of
   n quarters would have passed.

No ADR-418, ADR-442 or ADR-448 cohort data are read. Only public Ken French returns are used.
This is a calibration of the test, not a test of the score. It adds no trial.

**Prior exposure, disclosed.** Historical value and profitability premia are widely published and
known to the author in broad terms (value weak since about 2007). FINDING-373 read the
all-cap EW quintile files for skew and size only; it never computed a mean. The large-cap 5×5
files below have not been opened by this project. The POST2000 start is a round number, but it
falls at the dot-com peak, and the 2000–02 value rebound is the strongest in the post-war record.
That inflates the BM leg's mean and therefore P. For that reason a RECENT span (2010 Q1 on) is
reported, and it also triggers the reporting duty.

## Inputs (Kenneth R. French Data Library, monthly CSV zips)

- `25_Portfolios_ME_OP_5x5_CSV.zip` and `25_Portfolios_5x5_CSV.zip` (size × book-to-market).
- Only the single section whose title contains "equal weight" and "monthly". It must have exactly
  25 value columns. The last 5 are the largest size quintile (NYSE breakpoints): the runner refuses
  unless the 21st and 25th column names start with `BIG`.
- The runner records each zip's sha256 and size. Values are percent and are divided by 100. Any
  value ≤ −99.99 in a used column makes the runner refuse.

## Series (calendar quarters with all 3 months present, compounded as ∏(1 + r) − 1)

- **BIG_OP, BIG_BM:** the quarterly return of the BIG row's high cell (`BIG HiOP` / `BIG HiBM`)
  minus the quarterly return of the monthly average of the 5 BIG-row cells. Each is compounded
  separately before the subtraction. The BIG-row average stands in for the eligible universe's EW.
- **BIG_QV:** (BIG_OP + BIG_BM) / 2. This is the primary series.
- The quarters are those present in both files.
- **Spans:** `POST2000` = quarters from 2000 Q1 on (primary), `RECENT` = quarters from 2010 Q1 on
  (duty trigger, see below) and `FULL` = all quarters (descriptive).

Proxy limits, stated before the run: ADR-448 picks the top fifth of a combined quality-value score
(F-score and gross profitability plus value), not an average of two single sorts. French re-forms
portfolios each June on the previous fiscal year. The BIG row is wider than the 468-name ADR-448
universe. The averaged tilt is likely less volatile than a single combined-score fifth. Costs are
ignored: in ADR-448's account both legs pay the same 10 bp per side, so the excess barely moves. French cells are rebalanced monthly, while ADR-448's legs are
buy-and-hold for 63 sessions; for large caps over one quarter the difference should be small.
**Selection noise is likely double-counted.** A BIG HiX cell is a finite set of names, so its excess
already carries idiosyncratic dispersion. The noisy power is therefore conservative and the clean
power optimistic, and the finding reports both as a bracket. Firm counts per cell are not read.

## Measurement (raw series, not demeaned: the premium is kept)

- **Selection noise.** Each draw adds independent N(0, 0.0133²). This is cohort 1's rescaled
  random-selection σ (critical excess 2.19% / 1.645), because a real cohort's excess also carries
  selection noise that a broad sorted portfolio does not.
- **Power:** the share of B = 200,000 iid bootstrap samples of size n (with replacement,
  `numpy.random.default_rng(374)`) whose exact one-sided sign-flip p ≤ 0.05. The p-value is the
  share of all 2ⁿ sign assignments with a mean ≥ the observed mean − 1e-12, as in ADR-448. The
  runner cross-checks 200 draws at each n against `cohort_series_stats.sign_flip_test`.
  It reports power for n ∈ {6, 7, 8}, with and without the noise, for every series and span.
  The cross-check uses both noisy and noise-free draws, so tied bootstrap values are covered.
- **Noise sensitivity (descriptive):** for BIG_QV in POST2000 and RECENT, the n = 8 power and the
  MDE at the recent-regime σ_sel = 0.0178 (cohort 1's recent critical 2.93% / 1.645).
- **σ_cohort:** sqrt(var(series) + 0.0133²), with population variance.
- **Measured MDE:** for each series and span at n = 8 with the noise, the smallest δ on the grid
  0.000, 0.001, …, 0.080 at which the power of (demeaned series + δ) reaches 0.80, from one
  fixed sample of B = 50,000 draws (bootstrap indices and noise drawn once; common random numbers,
  so power is monotone in δ). If none reaches it, report `> 0.080`. A noise-free MDE is also
  reported.
- **Contiguous (descriptive):** for each n, the share of all runs of n consecutive quarters that
  pass, noise-free and with noise (the mean pass rate over 1,000 noise replicates per run). The
  window count and the number of non-overlapping windows are recorded, since overlapping windows
  are far from independent.
- **Lineage:** each file's CRSP vintage line, the git HEAD and the numpy version.
- **Moments:** quarter count, first and last quarter (`YYYYQn`), mean, standard deviation, skewness, and the t-statistic of the mean
  (mean / (sd / √count)).

## Refusal rule

Any refusal ends the run with **no reading**: a zip with other than one member, a missing-value
marker in a used quarter, an equal-weight monthly section count other than 1, a column count other
than 25, a data row with other than 26 cells or an unparseable value, a BIG-name check failure,
fewer than 80 POST2000 or 60 RECENT quarters, a cross-check mismatch, or an existing
`result.json.gz`. A fix is allowed only
as a committed protocol amendment before a re-run, and the amendment records the refusal message.
A refusal that leaves the outcome unseen is not a look.

## Decision rule (BIG_QV, POST2000, n = 8, with the noise)

Let P be that power.

- **POWER_ADEQUATE** if P ≥ 0.80.
- **POWER_LOW** if 0.50 ≤ P < 0.80.
- **POWER_INADEQUATE** if P < 0.50. This includes a non-positive POST2000 mean, where P is the
  test's size.

**Binding reporting duty (POWER_LOW or POWER_INADEQUATE, or RECENT/BIG_QV noisy power < 0.80).**
ADR-448's 2028 aggregate report prints P (noisy and clean), the RECENT power and the measured MDE
(BIG_QV, POST2000) next to its p-value. The duty is written into RUNBOOK §4 and next to the
FINDING-373 size duty in validation-methodology, in the commit that publishes the finding. A FAIL is written as "not informative
against a premium of the post-2000 historical size (power P)", never as evidence that the premium
is absent. Under POWER_ADEQUATE, a FAIL may be read as evidence against a premium of that size.

In every class, the ADR-448 text's "[ASSUMPTION] σ_cohort 2.5–3%" is cross-referenced to the
measured σ_cohort in the finding. ADR-448 itself is not edited. Nothing here changes ADR-448's test,
calendar or threshold.

## Review

Research-expert pre-run review: **APPROVE WITH CHANGES**. Required, all applied: (1) disclose the
dot-com start and add the RECENT span as a duty trigger; (2) disclose the noise double-count and
report noisy/clean as a bracket; (3) a noisy contiguous pass share plus window counts; (4) the
recent-regime noise sensitivity. Optional, applied: common random numbers for the MDE, the row-length
check, the missing-marker check restricted to used quarters, parse errors as refusals, lineage,
`YYYYQn` labels, a noise-free cross-check. Not applied: firm counts (disclosed instead).
