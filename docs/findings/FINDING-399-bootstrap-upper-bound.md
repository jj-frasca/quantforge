# FINDING-399 — The bootstrap upper bound assumes matching tails

2026-12-22 · Open for outside method review before any ADR-480 freeze.

A weakly powered comparison may be most informative about how large a
premium remains plausible. The registered annual upper bound can be
either smaller or larger than the one obtained by inverting the signed
bootstrap statistic. This matters even when the verdict is NULL.

## Which tail answers which question?

At ff950b104, [ADR-454 implementation choice 9](../evidence/ADR-454/implementation.md)
specifies `12 × (mean + q95 × SE)`. Both runners implement that choice
in `backend/app/research/cross_sectional/` (`preregistered_runner.py`
lines 191–195 and `adr480_runner.py` lines 280–283). The issue is in the
specification. ADR-480 §1 inherits the reported quantities.

In `preregistered_active_test.py`, `stationary_bootstrap_t` centres monthly
net active returns and `_studentised_rows` divides each resampled mean
by its own HAC standard error. Thus the signed pivot approximated by
these draws is T = (sample mean − population mean) / SE. Write q05 and
q95 for the two quantiles of the resampled statistic.

For positive SE, solving T ≥ q05 for the population mean gives

    population mean ≤ sample mean − q05 × SE.

That is the upper endpoint from one-sided 95% bootstrap-t inversion,
before annualisation. Adding q95 instead agrees when q95 = −q05.
Centring alone does not imply that equality. The Student-t reference
on the HAC branch is symmetric. The upper tail used to test for a
positive premium answers a separate question and stays unchanged.
Calibration of that rejection rate does not establish upper-bound coverage.

## Fixed arithmetic check

Independent research review preceded the check. With monthly mean zero
and SE 0.001, the following invented pivots give annual endpoints in
percent. NumPy linear quantiles on 21 entries select the second and
twentieth sorted values exactly.

| Pivot vector | q05 | q95 | Choice 9 | Inverted upper |
|---|---:|---:|---:|---:|
| A = [−4, −3, seventeen zeros, 2, 3] | −3 | 2 | 2.4% | 3.6% |
| −A | −2 | 3 | 3.6% | 2.4% |
| [−3, −2, seventeen zeros, 2, 3] | −2 | 2 | 2.4% | 2.4% |

All three quantile pairs matched hand arithmetic. These vectors illustrate
the formulas only. They establish neither the incidence nor the magnitude
of any discrepancy on market data, nor the coverage of either estimator.

## Disposition

Before freezing, the outside method reviewer should explicitly resolve
which endpoint can carry the 95% label. Preserve the original choice
and its provenance in any subsequent decision. Do not choose between
bounds after seeing outcomes. The zero-variance case is separate.

No runner, pre-registration, p-value, threshold or calibration changed.
No strategy trial, source read, resampling, portfolio formation or
evaluation window was needed. This finding supplies no alpha evidence.
