# FINDING-374: ADR-448's series has about 8% power against a premium of historical large-cap size

- **Date:** 2026-12-08
- **Status:** Pre-registered. The protocol `docs/evidence/FINDING-374/contract.md` was frozen in
  `c9327c83d` before any data was fetched. **Verdict: POWER_INADEQUATE.**
- **Consequence (pre-stated, binding):** ADR-448's 2028 aggregate report prints the power and the
  MDE below next to its p-value. A FAIL is written as "not informative against a premium of the
  post-2000 historical size (power 0.085)", never as evidence that the premium is absent. This is
  now in `docs/evidence/ADR-448/RUNBOOK.md` §4. No test, threshold, calendar or PASS/FAIL reading
  changes.
- **Evidence:** `docs/evidence/FINDING-374/result.json.gz` (`repo_head` `c9327c83d`, numpy 2.5.4).
  The runner's SHA-256 is `3be18973…5a35`, matching the frozen file. Source zips (Ken French Data
  Library, 202609 CRSP vintage): `25_Portfolios_ME_OP_5x5_CSV.zip` `8315899e…8d88`,
  `25_Portfolios_5x5_CSV.zip` `ec3a80f9…1557`.
- **Inputs:** the equal-weighted monthly returns of the largest-size row (NYSE breakpoints),
  compounded into calendar quarters, 1963 Q3 to 2026 Q3. No ADR-418, ADR-442 or ADR-448 cohort
  data were read. The study adds no trial.
- **Related:** ADR-448, FINDING-370, FINDING-372, FINDING-373

## Result

The series are the large-cap high cell minus the large-cap row mean, per quarter. QV is the
average of the OP and BM legs. "Power" is P(exact one-sided sign-flip p ≤ 0.05) at n = 8 from
200,000 iid bootstrap draws of the raw (not demeaned) quarters. "Noisy" adds selection noise
N(0, 0.0133²), and noisy and clean bracket the truth. The nominal size is 0.047. FINDING-372/373
put the actual size at 0.03–0.06 for skews like these.

| Span / series | Quarters | Mean / qtr | SD | t | σ_cohort | Power n=8 noisy / clean | MDE n=8 noisy / clean |
|---|---|---|---|---|---|---|---|
| **POST2000 / BIG_QV** (primary) | 107 | **0.41%** | 2.56% | 1.67 | **2.89%** | **0.085** / 0.084 | **2.8%** / 2.5% |
| RECENT (2010+) / BIG_QV | 67 | 0.41% | 2.32% | 1.43 | 2.67% | 0.079 / 0.075 | 2.5% / 2.1% |
| FULL (1963+) / BIG_QV | 253 | 0.35% | 2.10% | 2.65 | 2.49% | 0.088 / 0.094 | 2.4% / 2.0% |
| POST2000 / BIG_OP | 107 | 0.26% | 2.70% | 1.01 | 3.01% | 0.052 / 0.044 | 2.9% / 2.5% |
| POST2000 / BIG_BM | 107 | 0.56% | 5.61% | 1.03 | 5.77% | 0.079 / 0.081 | 5.6% / 5.4% |
| RECENT / BIG_OP | 67 | 0.04% | 2.23% | 0.16 | 2.60% | 0.037 / 0.027 | 2.5% / 2.1% |
| RECENT / BIG_BM | 67 | 0.77% | 5.30% | 1.19 | 5.46% | 0.066 / 0.064 | 4.9% / 4.6% |

- **Noise sensitivity** (σ_sel = 0.0178, the recent-regime value): primary power 0.083 and MDE
  3.0%; RECENT power 0.077 and MDE 2.8%.
- **Contiguous historical runs of 8 quarters, BIG_QV:** the share that would have passed is
  0.080 clean and 0.100 noisy (POST2000: 100 overlapping windows, only 13 non-overlapping). It is
  0.100 / 0.111 for RECENT (60 / 8) and 0.077 / 0.088 for FULL (246 / 31).
- Skew is positive in every QV span (0.48–1.19), the conservative side by FINDING-372.

## Reading

- **ADR-448's power assumption was right about σ and is what sinks it.** The assumed σ_cohort of
  2.5–3% is measured at 2.5–2.9%. The MDE is 2.5–3% per quarter, as ADR-448 said. But the premium
  a large-cap quality-value tilt has actually earned is about 0.4% per quarter, roughly
  **one-seventh of the MDE**. At that size the test passes about as often as it does when there is
  no premium at all (0.085 against a size of 0.03–0.06).
- **A 2028 FAIL therefore says almost nothing about a premium of historical size.** What the series
  can still deliver is the pre-stated one-sided 95% upper bound on the mean. That rules out a
  strong effect, which is ADR-448's own stated contribution for a weak one.
- **A 2028 PASS would be weak evidence too** (arithmetic, not pre-stated). Under a historical-size
  premium a PASS happens with probability about 0.085; under none, at most about 0.05. The
  likelihood ratio is therefore only about 1.4–2.8. A PASS would sooner indicate an excess several
  times the historical one, or luck, than confirm the historical premium.
- **The legs differ.** Since 2010 the large-cap profitability tilt within the size row has earned
  about zero (0.04% per quarter, t 0.16). The value leg is positive but twice as volatile. Neither
  leg is significant alone after 2000, and the averaged QV is significant only over the full
  1963+ history (t 2.65).
- **What would answer the question?** Not more prospective quarters at this pace. Even 32
  cohorts would put the SE near 0.5%, still above the premium. A point-in-time historical panel
  is the only route with the sample, and it is the peer's in-flight ADR-452.

## What this does not say

- Nothing about the ADR-448 score's own premium: the proxies are single-sort cells, not the
  combined score. The selection noise is probably double-counted; the clean column brackets it.
- French cells are rebalanced monthly and formed each June; ADR-448 buys and holds for one
  quarter. Firm counts per cell were not read.
- ADR-448 is unchanged and keeps running. Its test, n and cadence were registered before any
  cohort; changing them now would be a post-registration protocol change. A higher-powered design
  would need its own ADR and would not replace this series.
