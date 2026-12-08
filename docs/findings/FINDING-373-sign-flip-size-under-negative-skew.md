# FINDING-373: ADR-448's sign-flip test is marginally oversized under a negatively skewed profitability tilt

- **Date:** 2026-12-08
- **Status:** Pre-registered. The protocol `docs/evidence/FINDING-373/contract.md` was frozen in
  `6771b7375` before any data was fetched. **Verdict: SIZE_MARGINAL.**
- **Consequence (pre-stated):** ADR-448's aggregate report must print the estimated size next to its
  p-value. This is now written into `docs/evidence/ADR-448/RUNBOOK.md` §4. No test, threshold or
  PASS/FAIL reading changes.
- **Evidence:** `docs/evidence/FINDING-373/result.json.gz`. The runner's SHA-256 is
  `46fe3a6f…1f2b`, matching the frozen file. Source zips (Ken French Data Library, by SHA-256):
  `Portfolios_Formed_on_OP_CSV.zip` `2bdf5bdb…83cf`, `Portfolios_Formed_on_BE-ME_CSV.zip`
  `211a32e8…95de`, `F-F_Momentum_Factor_CSV.zip` `27ed60e5…b315`.
- **Inputs:** equal-weight monthly quintile returns, compounded into 253 calendar quarters,
  1963 Q3 to 2026 Q3. No ADR-418, ADR-442 or ADR-448 cohort data were read.
- **Related:** ADR-448, FINDING-370, FINDING-372, `cohort_series_stats.sign_flip_test`

## Result

The table gives the size of the exact one-sided sign-flip test at α = 0.05 under an imposed null
(each series demeaned). It uses an iid bootstrap with 200,000 draws per cell, so the Monte Carlo
SE is about 0.0005. The nominal attainable size is 0.0469 at n = 6, 7 and 8.

| Series | Skew | Excess kurt. | n = 6 | n = 7 | n = 8 | Diluted, n = 8 |
|---|---|---|---|---|---|---|
| TOP_OP: profitability Hi 20 − five-quintile mean | **−0.40** | 0.95 | **0.0610** | 0.0600 | 0.0594 | 0.0533 |
| TOP_BM: book-to-market Hi 20 − five-quintile mean | 1.26 | 4.49 | 0.0269 | 0.0272 | 0.0280 | 0.0310 |
| TOP_QV: (TOP_OP + TOP_BM) / 2 | 0.71 | 2.54 | 0.0310 | 0.0313 | 0.0311 | 0.0378 |
| UMD (stress, same quarters) | −0.62 | 4.43 | 0.0494 | 0.0504 | 0.0545 | 0.0551 |
| Control: iid normal | 0.12 | −0.31 | 0.0469 | 0.0469 | 0.0471 | — |

- **Decision rule:** the maximum tilt size is **0.0610** (TOP_OP, n = 6). That is above 0.060 and
  not above 0.075, so the verdict is **SIZE_MARGINAL**.
- **Margin:** the rule's line is crossed by about 2 Monte Carlo SEs at n = 6 only. At n = 7 and 8,
  TOP_OP sits at or below 0.060. The reading is "about 0.06 against a nominal 0.047".
- **UMD duty:** UMD's maximum is 0.0545, which is ≤ 0.075, so UMD's pre-stated reporting duty does
  not fire.
- **Exactness:** vectorized p-values matched `sign_flip_test` exactly on 200 draws at each n, for
  TOP_QV and UMD. The control reproduces the nominal size.

## Reading

- **The skew sign decides the direction, as expected.** The long-only profitability tilt is
  *negatively* skewed. Low-profitability stocks rally hard in junk rebounds, which gives rare large
  losses to the top quintile's excess. Under that skew the test over-rejects by about a quarter of
  its nominal size (0.061 vs 0.047). The value tilt and the combined tilt are positively skewed and
  conservative, as FINDING-372 found for the long-short factors.
- **Selection noise pulls it back toward nominal.** Adding FINDING-370's σ = 1.21% of
  random-selection noise per value brings TOP_OP to 0.053–0.054.
- **Momentum, the textbook crash-prone tilt,** stays near nominal on post-1963 quarters (0.049–0.055).
  Quarterly compounding and the post-1963 span soften its well-known monthly skew.
- **ADR-448 is a combined quality-and-value score.** Its excess shape plausibly lies between
  TOP_OP and TOP_QV, so the realistic size is probably 0.03–0.06. The disclosure covers the upper
  end.
- **The contiguous-block figures** (TOP_OP 0.057–0.077) are descriptive. Overlapping windows leave
  about 253/n independent samples, so these figures are noisy, and the contract does not read them.

## Not measured, and limits

- These are proxies. Equal-weight CRSP quintiles are dominated by microcaps, and ADR-448 holds S&P
  500 names. The proxies' tails are therefore probably heavier, which biases this verdict toward
  firing.
- French portfolios rebalance monthly. ADR-448's cohorts are buy-and-hold over 63 sessions, not
  calendar quarters.
- Power is not measured, and nothing here bears on whether the score works.
