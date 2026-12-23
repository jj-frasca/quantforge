# FINDING-401 contract: do two published tests hold their size at 180 months?

Written before any run, 2026-12-23 UTC. Synthetic data only. No market data, portfolio or trial.

**Why.** FINDING-400 puts the registered bootstrap's worst size above ADR-454's 0.06 limit. If the outside
reviewer agrees, ADR-480 needs another test. This measures the two obvious ones, chosen from the
literature and not by trying variants.

**Candidates.** Both rules come from Lazarus, Lewis, Stock & Watson (2018), *JBES* 36(4), 541-559.
- `ewc`: equal-weighted cosine variance with nu = floor(0.4 * M^(2/3)) = 12 terms, against Student-t(12).
- `nw_fixed_b`: Bartlett variance with S = ceil(1.3 * M^(1/2)) = 18, so lag 17 in this code's convention.
  Its critical values are simulated once from Gaussian white noise at M = 180 (400,000 draws).
- `hac_registered` (ADR-454 branch 1) is the reference.
No other tuning value is tried. Rounding is fixed here.

**Design.** M = 180. The same 18 cells as FINDING-400 (phi in {0, 0.2, 0.4}; t5, garch, gamma skew +1, -1,
+2, -2), 100,000 replicates each. The standard error of a rate near 0.05 is 0.0007.

**Outputs per cell.** Size of the one-sided 0.05 test; miss rate of the matching upper bound
`mean + c * SE`; power at a true mean of 2.49 long-run standard errors (ADR-454 section 10's 80 % point).

**Reading, fixed now.**
- A candidate holds its size if it is <= 0.06 in all six registered cells (t5 and garch).
- Among those that do, recommend the one with the higher mean power over the registered cells.
- If neither does, say so and recommend nothing.
- Skewed cells are reported as robustness. A candidate above 0.06 there keeps its reading, but the
  finding must say so beside the recommendation. Bound miss rates above 0.06 are treated the same way.

**Limits.** One run. The outside reviewer decides. This changes no method.
