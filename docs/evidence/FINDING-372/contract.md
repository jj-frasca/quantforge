# FINDING-372 protocol: is ADR-448's sign-flip test correctly sized under skewed quarterly excess?

This protocol was frozen and committed before any data was fetched for this study, in autonomous
Claude session #375 on 2026-12-08. The runner is `runner.py` beside this file.

## Question

ADR-448 ends in one exact one-sided sign-flip test of the mean per-cohort excess over EW, with
n = 6, 7 or 8 evaluable cohorts and α = 0.05. The test is exact only if, under the null, each
cohort's excess is **symmetric** about zero. Quarterly long-short returns of value and
profitability tilts are skewed. Does that skew materially inflate the test's size?

No ADR-418, ADR-442 or ADR-448 cohort data are read. This study uses public factor returns only.

## Inputs

- **Source:** Kenneth R. French Data Library, "Fama/French 5 Factors (2x3)" monthly CSV
  (`F-F_Research_Data_5_Factors_2x3_CSV.zip`). The runner records the zip's sha256 and its size.
- **Monthly rows:** from the first row (1963-07) through the last month present, read up to the
  annual section. Values are percent and are divided by 100.
- **Quarters:** calendar quarters with all 3 months present, compounded as ∏(1 + r) − 1.
- **Series:**
  - `HML`;
  - `RMW`;
  - `QV`, the monthly average (HML + RMW) / 2, then compounded;
  - `SYM`, a control: draws from a standard normal.
- **Null imposed:** each factor series is demeaned (its sample mean is subtracted). The test is
  scale-invariant, so the factor scale does not matter.

## Measurement

The p-value is the share of all 2ⁿ sign assignments whose mean is ≥ the observed mean − 1e-12, as
in `cohort_series_stats.sign_flip_test`. The runner cross-checks 200 draws against that function
exactly. **Size** is P(p ≤ 0.05). The nominal attainable size is 3/64, 6/128 or 12/256, which is
0.0469 for every n.

For each series and each n in {6, 7, 8}:
- **iid bootstrap:** B = 200,000 draws of n quarters with replacement, using
  `numpy.random.default_rng(372)`. The Monte Carlo standard error is about 0.0005.
- **Contiguous blocks:** every run of n consecutive quarters, which captures serial dependence.
  This is descriptive, since the blocks overlap.

The runner also reports each series' quarter count, skewness and excess kurtosis.

## Decision rule (on the iid bootstrap, factor series HML, RMW and QV only)

- **SIZE_OK** if the maximum size over the 3 series and 3 values of n is ≤ 0.060. ADR-448
  stands as written.
- **SIZE_INFLATED** if any size is > 0.075. Before 2028-12-15, an ADR must propose a correction:
  a test that is valid under asymmetry, or a stated adjustment to the critical value. The correction
  must be chosen without any cohort data.
- **SIZE_MARGINAL** otherwise. ADR-448's aggregate report must disclose the estimated size next to
  its p-value.

## Reading limits

- **The factor case is a deliberately skewed proxy.** A real cohort's excess also carries
  selection noise, which FINDING-370 found to be roughly symmetric with σ ≈ 1.2%. That noise
  dilutes the skew, so a factor-only size bounds the realistic size from the skewed side.
- **The null is imposed by demeaning.** This measures size only. Power is ADR-448's own
  "honest power" statement.
- **No real-time or cohort data are involved.** Nothing here bears on whether the score works.
