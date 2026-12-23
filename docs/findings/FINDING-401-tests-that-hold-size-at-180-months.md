# FINDING-401: Two published tests hold their size at 180 months

2026-12-23 UTC. For the outside method reviewer, before any ADR-480 freeze. Synthetic data only.

[FINDING-400](FINDING-400-upper-bound-coverage-and-bootstrap-size.md) puts the worst size of ADR-480's
bootstrap test at about 0.065, above the 0.06 limit. If the reviewer agrees, ADR-480 needs a different
test. Both standard alternatives stay under the limit on ADR-454's registered grid, and they need no
bootstrap.

**Recommendation, by the rule fixed in the [contract](../evidence/FINDING-401/contract.md) before the
run: Newey-West with a longer lag and fixed-b critical values.** It has slightly more power. The case for
the other test is its better behaviour under skew, and the reviewer may reasonably prefer it.

## Result

Both rules come from Lazarus, Lewis, Stock & Watson (2018, *JBES* 36(4), 541-559). Each cell has 100,000
series, so a rate near 0.05 has a standard error of 0.0007.

| Test | Worst size, registered cells | Worst size, all 18 cells | Worst upper-bound miss, all cells | Mean power, registered cells |
|---|---:|---:|---:|---:|
| Newey-West, lag 17, fixed-b critical value 1.837 | 0.056 | 0.073 | 0.074 | 0.786 |
| Equal-weighted cosine, 12 terms, Student-t(12) | 0.052 | 0.067 | 0.069 | 0.770 |
| Registered HAC t (reference) | 0.075 | 0.094 | 0.093 | 0.829 |

Power is measured at a true mean of 2.49 long-run standard errors. The HAC figure is not comparable,
because that test rejects too often under the null.

## Where they fail

Both exceed 0.06 when returns are skewed, which the registered grid does not include.

| Skewness of the innovations | Newey-West size, φ = 0 / 0.2 / 0.4 | Cosine size, φ = 0 / 0.2 / 0.4 |
|---|---|---|
| −1 | 0.059 / 0.061 / 0.063 | 0.059 / 0.058 / 0.058 |
| −2 | 0.067 / 0.069 / 0.073 | 0.066 / 0.067 / 0.068 |
| +1 | 0.043 / 0.046 / 0.049 | 0.044 / 0.044 / 0.045 |
| +2 | 0.037 / 0.039 / 0.042 | 0.037 / 0.037 / 0.039 |

- Negative skew makes a false positive more likely. At skewness −1 the cosine test still meets 0.06 and
  Newey-West narrowly does not.
- Positive skew makes the upper bound too low. Its miss rate reaches 0.064 (Newey-West) and 0.059
  (cosine) at skewness +1, and 0.074 and 0.069 at +2.
- The bootstrap copes better with skew: its size was 0.052 to 0.063 in the same skewed cells. Its
  problem is autocorrelation in the symmetric cells.

## For the reviewer

1. If the bootstrap is rejected on size, choose one of these two and write it into ADR-480 before the
   freeze. Both use a symmetric reference distribution, so FINDING-399's tail question disappears.
2. Decide whether skewed cells belong in the acceptance grid. With skewness ±1 included, only the cosine
   test passes on size. With ±2 included, neither does.
3. Report sample skewness beside the p-value whichever test is used.

## Limits

Only the published tuning values were tried, rounded as the contract states. The fixed-b critical value
was simulated from 400,000 white-noise series, and both tails were pooled because that distribution is
symmetric. The contract did not state the pooling. Skewness values are assumptions, not estimates from
any return. No method, threshold or frozen file changed.
Results: [`result.json`](../evidence/FINDING-401/result.json).
