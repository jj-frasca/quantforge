# FINDING-370 protocol: the noise floor of a 63-session, 94-name cohort against its eligible EW

This protocol was frozen and committed before any price was fetched for this study, in autonomous
Claude session #374 on 2026-12-08. The runner is `runner.py` beside this file.

## Question

ADR-418 (2027-02-11) and ADR-442 (2027-03-18) will each report one 63-return-session excess
return of an equal-dollar top-quintile cohort over its equal-dollar eligible universe. Neither ADR
states how large an excess has to be before it can be told apart from **picking names at random**.
This study measures that noise floor *before* either result exists, so the results are read against
it rather than in hindsight.

## Inputs (no cohort outcome is used)

- **Universe U:** the 468 `symbol`s of `eligible_original_records` in
  `docs/evidence/ADR-442/cohort.json.gz`. Only the symbols are read. The runner never reads the
  selection, the scores or the ranks.
- **Prices:** yfinance daily closes adjusted for splits and dividends (`auto_adjust=True`), from
  2015-01-02 to 2026-11-30 inclusive. Every price is from before ADR-442's entry (2026-12-14), and
  none is from either cohort's holding window.
- **Windows:** consecutive, non-overlapping blocks of 64 closes (63 returns), counted backwards
  from the last common trading day ≤ 2026-11-30. Within each window, a symbol is used only if it
  has all 64 closes.

## Measurement

In each window with at least 300 available symbols:
- draw 2,000 random subsets of size k = round(0.2 × available), the cohort's quintile share,
  with `numpy.random.default_rng(370)`;
- compute each subset's buy-and-hold equal-dollar return (entry at the first close, exit at the
  last) minus that of all available symbols;
- report the standard deviation σ_w across draws.

Costs cancel to first order, because both accounts pay 10 bp a side, so excess is measured gross.

## Reported quantities (no decision rule; a calibration)

- the median of σ_w over windows, and its 10th and 90th percentiles;
- the number of windows;
- the one-sided α = 0.05 critical excess 1.645 × median σ_w, and the 80%-power minimum detectable
  effect (MDE) (1.645 + 0.842) × median σ_w;
- σ_w in the most recent 8 windows, which shows the current-regime level.

## Interpretation rule (stated now, binding on how the results are reported)

When ADR-418's or ADR-442's excess over EW is reported, it must be shown next to this study's
critical excess and MDE. An excess smaller in absolute value than the critical excess is reported
as **indistinguishable from a random selection of the same size**. This rule does not change
either ADR's own pre-registered pass/fail reading. It adds a mandatory context line.

## Limits

- Random-subset dispersion is a **lower bound** on a factor portfolio's noise. A real
  top-quintile cohort carries systematic tilts (size, sector, factor), which add risk that
  random draws average away. The true MDE is larger.
- The universe uses today's constituents, so it is survivorship-biased. That affects the level of
  returns more than the dispersion of subsets.
- There are zero economic trials, returns of any sealed selection, or gates.
