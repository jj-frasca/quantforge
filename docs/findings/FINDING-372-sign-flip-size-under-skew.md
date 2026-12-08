# FINDING-372: ADR-448's sign-flip test is conservative under the skew of quarterly value and profitability returns

- **Date:** 2026-12-08
- **Status:** Pre-registered (protocol `docs/evidence/FINDING-372/contract.md`, frozen in
  `2da94aa5c` before any data was fetched). **Verdict: SIZE_OK.** ADR-448 stands as written.
- **Evidence:** `docs/evidence/FINDING-372/result.json.gz`. The runner's SHA-256 is
  `284f32b8…cd31`, matching the frozen file. The source zip's SHA-256 is `17d7a575…ed26`
  (11,971 bytes).
- **Inputs:** Ken French "Fama/French 5 Factors (2x3)" monthly returns, compounded into 253
  calendar quarters from 1963 Q3 onward. No ADR-418, ADR-442 or ADR-448 cohort data were read.
- **Related:** ADR-448 (the single aggregate test), FINDING-370 (the per-cohort noise floor),
  `cohort_series_stats.sign_flip_test`

## Result

The table shows the size of the exact one-sided sign-flip test at α = 0.05 under an imposed null
(each series demeaned). The iid bootstrap uses 200,000 draws per cell; its Monte Carlo SE is about
0.0005. The nominal attainable size is 0.0469 for n = 6, 7 and 8.

| Series | Skewness | Excess kurtosis | n = 6 | n = 7 | n = 8 |
|---|---|---|---|---|---|
| HML | 0.44 | 2.08 | 0.0365 | 0.0329 | 0.0319 |
| RMW | 0.62 | 6.58 | 0.0383 | 0.0388 | 0.0393 |
| QV = (HML + RMW) / 2 | 1.06 | 9.35 | 0.0279 | 0.0288 | 0.0297 |
| Control: iid normal | −0.38* | 0.01 | 0.0466 | 0.0471 | 0.0465 |

\* This is the sample skewness of the control's 253-draw base. The iid cells draw fresh normals.

- **Decision rule:** the maximum factor size is **0.0393**, which is ≤ 0.060, so the verdict is
  **SIZE_OK**.
- **Exactness:** the runner's vectorized p-values matched `sign_flip_test` exactly on 200 draws.
- **Control:** the normal control reproduces the nominal size, so the procedure is exact under
  symmetry.

## Reading

- **Skew makes the test conservative.** Demeaned quarterly value and profitability returns are
  *positively* skewed, with many small losses and a few large gains. For a one-sided test of a
  positive mean, that makes rejection harder under the null. The test then under-rejects
  (0.028–0.039 against 0.047), so ADR-448's PASS threshold is, if anything, stricter than its
  nominal 5%.
- **The cost is power, not validity.** The skewed factor case is the extreme. Real cohort excess
  adds roughly symmetric selection noise (σ ≈ 1.2%, FINDING-370), which pulls the size back
  toward nominal.
- **Contiguous blocks** are descriptive only: 0.040–0.057 for the factors. The overlapping
  windows give about 253/n independent samples, so these figures are noisy. The control's 0.11–0.14
  shows how noisy: that control base is one fixed, non-demeaned normal sample, as the contract
  specified. They are not read as evidence either way.

## Not measured

- **Negative skew.** A *negatively* skewed cohort excess, as in a crash-prone tilt, would push
  size the other way. Neither measured factor shows that, and this study does not measure it.
- **Power.** ADR-448's own "honest power" statement covers it.
- **Nothing here bears on whether the score works.**
