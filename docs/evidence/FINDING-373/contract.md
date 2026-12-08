# FINDING-373 protocol: sign-flip size under quintile-tilt and negatively skewed quarterly excess

This protocol was frozen and committed before any data was fetched for this study, in autonomous
Claude sessions #376–377 on 2026-12-08. The research-expert pre-run review was APPROVE WITH
CHANGES; all 5 required changes were applied, plus the per-n cross-check, the SYM dilution drop
and the tie report. The runner is `runner.py` beside this file.

## Question

FINDING-372 found ADR-448's exact one-sided sign-flip test conservative under the positive skew of
quarterly long-short HML/RMW returns. It explicitly did not measure **negative** skew, which pushes
size the other way: a null sample with many small gains and rare large losses usually contains no
large loss at n = 6–8, so every value is positive and p = 1/2ⁿ.

ADR-448's statistic is a long-only top-quintile return minus the eligible equal-weight universe,
not a long-short factor. Two questions:

1. **Verdict question.** Under top-quintile-minus-universe proxies built from public sorted
   portfolios on operating profitability and book-to-market, is the test's size ≤ 0.060?
2. **Stress question (descriptive, no verdict).** Under momentum's strongly negatively skewed
   quarterly returns, how large does the size get?

No ADR-418, ADR-442 or ADR-448 cohort data are read. Only public Ken French returns are used.

## Inputs (Kenneth R. French Data Library, monthly CSV zips)

- `Portfolios_Formed_on_OP_CSV.zip` and `Portfolios_Formed_on_BE-ME_CSV.zip`. Section
  **"Equal Weight Returns -- Monthly"** only. Columns `Lo 20`, `Qnt 2`, `Qnt 3`, `Qnt 4` and
  `Hi 20`.
- `F-F_Momentum_Factor_CSV.zip`: the monthly `Mom` column, up to the annual section.
- The runner records each zip's sha256 and size. Values are percent and are divided by 100. Any
  value ≤ −99.99 (French's missing marker) in a used column makes the runner refuse.

## Series (calendar quarters with all 3 months present, compounded as ∏(1 + r) − 1)

- **TOP_OP, TOP_BM:** quarterly return of `Hi 20` minus the quarterly return of the monthly
  average of the five quintiles. Each is compounded separately before subtracting. The five-quintile
  average stands in for the eligible-universe EW. It is a proxy: NYSE breakpoints make quintile
  counts unequal.
- **TOP_QV:** (TOP_OP + TOP_BM) / 2, quarterly.
- **UMD:** quarterly compounded `Mom` over the **same quarters as the tilt series** (from 1963 Q3,
  not 1927, so the 1932–33 quarters are excluded). It is a long-short stress case with no verdict.
  The runner refuses if any tilt quarter is missing from it.
- **SYM:** control, standard normal draws.
- **Null imposed:** each series is demeaned. The test is scale-invariant.

## Measurement

Same as FINDING-372. The p-value is the share of all 2ⁿ sign assignments whose mean is ≥ the
observed mean − 1e-12. The runner cross-checks 200 draws exactly against
`cohort_series_stats.sign_flip_test`. Size is P(p ≤ 0.05), and the nominal attainable size is
0.0469 for n = 6, 7 and 8.

- **iid bootstrap:** B = 200,000 draws per (series, n), `numpy.random.default_rng(373)`.
  The Monte Carlo SE is about 0.0005.
- **Diluted (descriptive, factor and tilt series only; not SYM):** the same draws plus independent N(0, 0.0121²) per value. This is
  FINDING-370's random-selection σ, added because a real cohort's excess also carries selection
  noise.
- **Contiguous blocks (descriptive):** every run of n consecutive quarters.
- **Moments:** quarter count, skewness and excess kurtosis of each demeaned series.
- **Ties (descriptive):** the share of iid draws holding a repeated value, since resampling with
  replacement creates ties.
- **Exactness:** the cross-check runs 200 draws at each n in {6, 7, 8}, on TOP_QV and on UMD.

## Refusal rule

Any refusal ends the run with **no reading**: a missing-value marker, an equal-weight section
count other than 1, a missing quarter, a cross-check mismatch, or an existing `result.json.gz`.
A fix is allowed only as a committed protocol amendment before a re-run, and the amendment records
the refusal message. A refusal that leaves the outcome unseen is not a look.

## Decision rule (iid bootstrap, undiluted, series TOP_OP, TOP_BM and TOP_QV only)

- **SIZE_OK** if the maximum size over the 3 series and 3 values of n is ≤ 0.060. ADR-448
  stands as written.
- **SIZE_INFLATED** if any size is > 0.075. Before 2028-12-15, an ADR must propose a correction:
  a test valid under asymmetry, or a stated adjustment to the critical value. It must be chosen
  without any cohort data.
- **SIZE_MARGINAL** otherwise. ADR-448's aggregate report must disclose the estimated size next to
  its p-value.

**UMD consequence (reporting only, pre-stated):** if UMD's maximum undiluted iid size is > 0.075,
the ADR-448 aggregate report must also print the sample skewness of the n cohort excesses. If that
skewness is negative, the report must state that the test is not size-controlled under
momentum-like negative skew, and give the UMD size at that n. UMD never changes the verdict or the
PASS/FAIL reading. A momentum-sized skew is a stress bound, not the expected shape of a
quality/value excess.

## Reading limits

- These are proxies. NYSE-breakpoint quintiles of single sorts over 1963 onward, rebalanced
  annually, are not ADR-448's maintained combined score on the S&P 500 roster.
- The calendar quarter stands in for the 63-session cohort.
- **Microcaps.** EW quintiles of the CRSP universe are dominated by microcaps, while ADR-448 holds
  S&P 500 names. The proxies' tails are probably heavier than a real cohort's. So SIZE_INFLATED is
  biased toward firing, and SIZE_OK is the more trustworthy reading.
- **Rebalancing.** French portfolios rebalance monthly within the quarter. ADR-448's `net_value`
  is buy-and-hold over the cohort.
- **If all three tilt series come out positively skewed,** the verdict answers only the
  long-only-tilt-shape question. The negative-skew evidence then rests on UMD alone, which is
  descriptive.
- Only size is measured. Nothing here bears on whether the score works.
- FINDING-372's factor results stand. This adds the long-only tilt shape and a negative-skew bound.
