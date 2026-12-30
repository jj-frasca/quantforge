# FINDING-596 — Troubled loans missed all five rises in charge-offs

**30 December 2026 · Historical development · [ADR-588](../adr/ADR-588-noncurrent-loans.md)**

The inventory of troubled loans gave one warning in 13 quarters. It was
wrong. The rule got **7 of 13** directions right (54%). Carrying forward
the latest loss rate got **8 of 13** (62%). Retire the rule. There is no
basis here for testing it on a later sample or using it to rank banks.

We asked whether a rising share of loans at least 90 days past due or on nonaccrual
foreshadowed larger write-offs net of recoveries. In 2005 Q3 that share
rose from 0.71% to 0.74%. The report came out on 22 November. The first
full quarter ahead was 2006 Q1. Its annualized net charge-off rate was
0.32%, down from 0.51% at the origin (−19 basis points).

| Forecast | Actual rise | Actual flat or down |
| --- | ---: | ---: |
| Rise | 0 | 1 |
| Flat or down | 5 | 7 |

## How much can we learn?

Both rules made identical calls 12 times. Removing targets in 2006 leaves
a tie. Removing any other single target year leaves the rule one hit behind.
Only one disagreement tells us little about what happens in a cycle with
widespread deterioration. Four targets were fourth quarters and three
each were first, second and third quarters. There is no seasonal adjustment.
The sample is short, the horizons overlap and institutions enter and leave
the aggregate. These observations do not support an independent-trials
confidence interval or a conclusion about individual lenders.

One development comparison, no tuning or later test. This measured an
operating outcome. No market returns, transaction costs or alpha were estimated.

## Every forecast

Changes in basis points. The first change is from the prior issue to the
origin. The second is from the origin to the target. A tie counts as no
rise for both. Carrying forward the origin rate always predicts no rise.

| Origin | Noncurrent change | Target | Charge-off change | Rule | Rule correct | Carry correct |
| --- | ---: | --- | ---: | --- | --- | --- |
| 2003 Q2 | -7 | 2003 Q4 | +0 | no rise | yes | yes |
| 2003 Q3 | -7 | 2004 Q1 | -8 | no rise | yes | yes |
| 2003 Q4 | -5 | 2004 Q2 | -21 | no rise | yes | yes |
| 2004 Q1 | -11 | 2004 Q3 | -14 | no rise | yes | yes |
| 2004 Q2 | -12 | 2004 Q4 | +3 | no rise | no | no |
| 2004 Q3 | -4 | 2005 Q1 | -3 | no rise | yes | yes |
| 2004 Q4 | -5 | 2005 Q2 | -19 | no rise | yes | yes |
| 2005 Q1 | -5 | 2005 Q3 | +4 | no rise | no | no |
| 2005 Q2 | -4 | 2005 Q4 | +18 | no rise | no | no |
| 2005 Q3 | +3 | 2006 Q1 | -19 | rise | no | yes |
| 2005 Q4 | +0 | 2006 Q2 | -25 | no rise | yes | yes |
| 2006 Q1 | -3 | 2006 Q3 | +8 | no rise | no | no |
| 2006 Q2 | -1 | 2006 Q4 | +11 | no rise | no | no |

## Source cells

FDIC, Quarterly Banking Profile, accessed 30 December 2026. Calculations
are ours. Each link identifies the archived report, its publication date
and its PDF. All-institution columns include banks and thrifts, excluding
insured branches of foreign banks. We checked both presentations of the
aggregate (by concentration and by size) against each other.

- **NC** is the quarter-end noncurrent percentage of total loans and leases
  from Table V-A. **NCO** is the standalone annualized charge-off rate
  net of recoveries from Table III-A in Q1–Q3 and IV-A in Q4.
  The FDIC performance ratios use period-average balances, as described
  in the [2003 Q1](https://archive.fdic.gov/view/fdic/9132) and
  [2006 Q4](https://archive.fdic.gov/view/fdic/9117) notes. Three issues
  omit the general average-balance text (2004 Q2, 2005 Q2 and 2005 Q4)
  but retain the same quarterly performance line and units.
- Both columns below are basis points. Dashes mark unused cells. The
  archive publication day and PDF creation day imply the same next full
  quarter in all 16 cases. The files have 2019 modification dates. The
  hashes identify these archived copies and cannot certify release-day bytes.

| Issue | Published | PDF created | NC | NCO | PDF SHA-256 |
| --- | --- | --- | ---: | ---: | --- |
| [2003 Q1](https://archive.fdic.gov/view/fdic/9132) | 2003-06-04 | 2003-06-09 | 131 | — | 3b3ee2e8fb93a95781bdd9d3a5b28d2b64a46fc2db75027d3085ab4652ce96b1 |
| [2003 Q2](https://archive.fdic.gov/view/fdic/9131) | 2003-09-04 | 2003-09-17 | 124 | 79 | 896584744f5770c7bdaa460882b52f1e4f3eace03fc79131c9692a1a413f40e3 |
| [2003 Q3](https://archive.fdic.gov/view/fdic/9130) | 2003-12-03 | 2003-12-04 | 117 | 72 | b8e0d117b6da42a35e0b8b6bc33e7a784c0f68e29689edb34ea39d63a6c33697 |
| [2003 Q4](https://archive.fdic.gov/view/fdic/9129) | 2004-02-26 | 2004-03-02 | 112 | 79 | 667339054660dcd58b4f41261ec6711f0b608bfb02a44e560e0313efea914bda |
| [2004 Q1](https://archive.fdic.gov/view/fdic/9128) | 2004-05-27 | 2004-06-07 | 101 | 64 | 69846d3d5854e6c62ea30fbd019860f7d28da4a098b7c99b5f2a0f35ba1f4ce1 |
| [2004 Q2](https://archive.fdic.gov/view/fdic/9127) | 2004-08-26 | 2004-08-25 | 89 | 58 | 7f0d116d92619c25d6be509bc1574aeb375cc7516a87d029bb78e5cf83c19410 |
| [2004 Q3](https://archive.fdic.gov/view/fdic/9126) | 2004-11-23 | 2004-12-08 | 85 | 50 | 87970f49dd44fafbf5264c6e5315cf5082f75d4dbe8d40e833ca73e856098ce8 |
| [2004 Q4](https://archive.fdic.gov/view/fdic/9125) | 2005-02-24 | 2005-03-31 | 80 | 61 | 1f18c1540341c3637b57c71bdb69fc1fb65538e15d95fc86bad0e6eae19e0da0 |
| [2005 Q1](https://archive.fdic.gov/view/fdic/9124) | 2005-05-26 | 2005-06-14 | 75 | 47 | a0e6ed97fa49543e60bc343bffa0137e9ab5942fd7f7dd49cff5f9635b86ac82 |
| [2005 Q2](https://archive.fdic.gov/view/fdic/9123) | 2005-08-25 | 2005-08-24 | 71 | 42 | 909d0bb7b8cfb606fabeb55c53f9e1c796f12c3fdb05ba228156a546453ae9c3 |
| [2005 Q3](https://archive.fdic.gov/view/fdic/9122) | 2005-11-22 | 2005-12-01 | 74 | 51 | 0e6749d6530be199486e3834808efd9b70e8d8da80348578f866061ba4e1853a |
| [2005 Q4](https://archive.fdic.gov/view/fdic/9121) | 2006-02-28 | 2006-02-27 | 74 | 60 | 95961dc77e3f1c0f337301e50e3244b8e5543160a3efbc72793eb55446403981 |
| [2006 Q1](https://archive.fdic.gov/view/fdic/9120) | 2006-05-25 | 2006-06-02 | 71 | 32 | 158721a5675633328bfe8c0d3f50dfbb7a5ecd93e8ea0ab25317ecc962b115d5 |
| [2006 Q2](https://archive.fdic.gov/view/fdic/9119) | 2006-08-24 | 2006-09-01 | 70 | 35 | 666361f2b24d8afca4bd49a95569903136a579ec7be5fd1309c103ca7e44bf2f |
| [2006 Q3](https://archive.fdic.gov/view/fdic/9118) | 2006-11-21 | 2006-12-01 | — | 40 | 09bef09449bf4d57ad4d7f04d96cd50501c61ef14c3f29ea09eb6d39dafde304 |
| [2006 Q4](https://archive.fdic.gov/view/fdic/9117) | 2007-02-22 | 2007-03-16 | — | 46 | fd13a62dd1aef98489ed0796f25854ee9ef7e156a88611ec98b906635682ea5b |
