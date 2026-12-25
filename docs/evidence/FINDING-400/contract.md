# FINDING-400 contract: coverage of the two candidate upper bounds

Written before the run, 2026-12-23 UTC. Synthetic data only. No market data, portfolio or trial.

**Question.** FINDING-399 shows that ADR-454 choice 9 (`mean + q95 * SE`) and the inverted pivot
(`mean - q05 * SE`) differ when the bootstrap t* is skewed. It measured neither one's coverage.
How often does each fall below the true mean?

**Known before this contract.** At M = 180 and seed 454 the registered calibration rejects the HAC
branch (largest size 0.0778) and accepts the bootstrap (largest 0.0551). So the bootstrap bound is
the one ADR-480 would report. All six registered cells have symmetric innovations.

**Design.** M = 180, lag from `newey_west_lag`, mean block 6. AR(1) with phi in {0, 0.2, 0.4} and a
100-step burn-in, true mean zero. Six innovations, each at unit variance: the registered `t5` and
`garch`, plus centred gamma with skewness +1, -1, +2 and -2. 10,000 replicates per cell. Each replicate
calls the product's own `stationary_bootstrap_t` with 999 resamples (the real run uses 10,000), so this
is the full double loop, not warp-speed. Seeds are fixed in `runner.py`.

**Outputs per cell.** Miss rate of each upper bound (share of replicates with the bound below zero;
nominal 0.05), mean of each multiplier on SE, and the rejection rate of the one-sided test at 0.05.
The Monte Carlo standard error of a rate near 0.05 is 0.0022.

**Reading, fixed now.**
- An endpoint supports a 95 % label on this grid if its miss rate is <= 0.06 in every cell. This is
  ADR-454's own size tolerance, applied to the point estimate as ADR-454 applies it.
- If only one endpoint passes, recommend that one. If both pass, recommend the inverted endpoint on
  FINDING-399's algebra. If neither passes, recommend the one with the smaller worst miss rate and
  say its label needs the measured rate beside it.
- The test's rejection rate is descriptive. It does not reopen ADR-454's registered calibration.

**Limits.** Gamma skewness of 1 and 2 is an [ASSUMPTION] about plausible and severe monthly skew, not
an estimate from any return. The outside reviewer decides. This run changes no method.
