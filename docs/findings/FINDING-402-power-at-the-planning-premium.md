# FINDING-402 — What could 180 months detect at a 1% annual premium?

2026-12-23 UTC · Analytic planning check for the outside ADR-480 reviewer

At **1% annual net active return**, even a test given the true volatility
detects the premium only **12–25%** of the time in the simple Gaussian
model below. A failure to reject would be common even if the assumed
premium were real. The upper bound on plausible returns therefore matters
alongside the verdict. Its coverage still needs review (FINDING-399–401).

## Comparison fixed before arithmetic

[ADR-454 §10](../adr/ADR-454-preregister-gross-profitability-n1-test.md)
puts the premium on the order of 1% and assumes annual tracking error of
4–8%. Treat 1% as an assumed **net** arithmetic mean here. The proposed
[ADR-480](../adr/ADR-480-adr454-rule-on-month-end-returns.md) comparison
charges the GP/A top fifth and the eligible equal-weight benchmark 10 bp
on their own one-way turnover. No turnover is estimated or deducted again.
The 180 monthly slots run from July 2011 through June 2026. The roster
depends on later corroboration, so any eventual estimate is retrospective.

After independent research review, check whether even the optimal
known-variance test falls short of 80% power at **both** tracking-error
endpoints. Use a one-sided test of nonpositive mean at actual size 5%.
Compare the exact power of the 12-term cosine statistic in
[FINDING-401](FINDING-401-tests-that-hold-size-at-180-months.md) under
the same assumptions. Its orthogonal basis permits a closed-form check.
No method ranking, new simulation, strategy selection, trial or look at
market outcomes. The existing 2.49 standard-error alternative was known.

| Annual tracking error | Annual mean at 2.49 SE | 1% in SE | Known-volatility ceiling | Cosine power |
|---:|---:|---:|---:|---:|
| 4% | 2.572% | 0.9682 | 24.93% | 23.25% |
| 8% | 5.143% | 0.4841 | 12.29% | 11.75% |

Both ceilings fall short. FINDING-401's mean powers of 0.786 and 0.770
refer to the larger standardized effect on six synthetic cells. Neither
is a detection probability at the 1% planning premium.

## Derivation and checks

Assume independent Gaussian monthly net differences with mean μ/12 and
standard deviation σ/√12 for annual mean μ and tracking error σ.
The standardized shift is δ = √15 μ/σ. Hence 2.49 SE means annual
μ = 2.49 σ/√15. With known variance the likelihood ratio for a positive
shift increases with the sample sum. Rejecting in its upper 5% tail
therefore maximizes power at each positive shift, giving Φ(δ − z₀.₉₅).

For the [cosine runner](../evidence/FINDING-401/runner.py) at 0955ffef2,
take M = 180 and columns √(2/M) cos(π(i − ½)j/M) for i = 1,…,M and
j = 1,…,12. Together with the constant column 1/√M these are orthonormal.
The Gaussian projections are independent. Only the constant projection
has nonzero mean under the alternative. In monthly standard deviation
units the statistic is thus (Z + δ)/√(V/12), with Z standard normal
and V independently chi-squared with 12 degrees of freedom.

Reproduce with SciPy using `c = t.isf(.05, 12)` and `nct.sf(c, 12, δ)`.
As a separate calculation, integrate Φ(δ − c√(v/12)) against the
chi-squared density over positive v. Across zero and both shifts the
largest absolute difference was below 2 × 10⁻¹⁶. Both tests returned
0.05 at zero within 10⁻¹⁰. The largest absolute entry of the basis Gram
matrix minus identity was below 3 × 10⁻¹⁵.

The ceiling applies only to tests using these observations with size
at most 5% under this model. The calibration tolerance is 6%. Serial
dependence, skew, volatility clustering and the registered innovation
laws fall outside the calculation. It gives no joint probability of
passing the three additional Sharpe conditions. No method, threshold,
source policy or freeze changed. The alpha case is unchanged.
