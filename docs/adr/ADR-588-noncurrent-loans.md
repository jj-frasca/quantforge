# ADR-588 — Do rising noncurrent loans warn of greater credit losses?

**Accepted for development only, 30 December 2026.** Director clearance
09:20 UTC. Independent review approved the revised archive timing rule
before extraction. No prior test of this mechanism found.

## Decision before extracting outcomes

A loan moving into nonaccrual or serious delinquency may be written off
after collection attempts fail. Test one aggregate directional forecast
against carrying forward the last quarterly loss rate. The question is
whether the stock of troubled loans gives early warning beyond the latest
realized loss rate.

Use the [FDIC archive](https://archive.fdic.gov/cbrowse?parentId=fdic%3A9072)
Quarterly Banking Profile, government-produced all-institution figures only
under its [public-domain statement](https://archive.fdic.gov/Content%20and%20Copyright).
Use the first complete calendar years with combined coverage in the standalone
format. [2002 Q3](https://archive.fdic.gov/view/fdic/9134) still separates banks
and thrifts, [Q4](https://archive.fdic.gov/view/fdic/9133) combines them and
[2007 Q1](https://archive.fdic.gov/view/fdic/9116) begins FDIC Quarterly.
Only the boundary formats were checked for selection. Freeze 2003 Q1 through
2006 Q4 (archive 9132 through 9117). No other period or subgroup.

- Use each quarter's own archived edition, all FDIC-insured institutions,
  including savings institutions and excluding insured branches of foreign
  banks. Use all loans and leases across sizes. Table V-A gives the percentage
  noncurrent at quarter end (90 days or more past due or on nonaccrual).
  Use the annualized net charge-offs to loans and leases performance ratio
  for the standalone quarter over average balances. Select by quarter heading
  (III-A for Q1–Q3, IV-A for Q4), never the cumulative figure.
- At each of 13 origins from 2003 Q2 through 2006 Q2, compare noncurrent
  share to the preceding quarter's own edition. A strict rise predicts
  a strictly higher net charge-off rate than at the origin. Otherwise
  predict unchanged or lower. Use the displayed hundredths of a percent.
  Ties are nonrises. No seasonal adjustment or tuning.
- Use end of the official full-report publication day. Target the first
  calendar quarter starting strictly afterward. Check PDF creation agrees
  on the release quarter, even where the exact day differs. Require 16
  consistent editions, dates and definitions, complete needed cells and
  13 distinct targets or stop without scoring. No replacements or revised
  histories. Archive modification dates preclude release-day byte assurance.
- Score once. Report every paired call, confusion counts, target seasons and
  difference in correct calls against persistence (always nonrise). Only
  strictly more correct calls is a development lead. Report the range of
  count differences leaving out each target year as a dependence diagnostic
  only. No inference from treating overlapping forecasts as independent.
- One operating hypothesis, no fitted parameters, no strategy trials, trades,
  costs or return claims. No later evaluation allocated. All post-2006
  outcomes stay outside the test. Further work requires a separate untouched
  sample, independent review and authorization. ADR-018/036 remain unchanged.

## Alternatives and reversal

A current time series may include later revisions. Individual banks would
require entry, exit and merger accounting. The fixed aggregate avoids those
choices but its membership can change and this short sample misses later
credit cycles. Retire the rule by retaining the receipt and taking no
further action. No production path depends on it.
