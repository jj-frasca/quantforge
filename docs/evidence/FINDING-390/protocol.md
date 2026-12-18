# Outgoing carried-June conformance protocol

Recorded before witness execution, 2026-12-18, source
44919952e5fcf8935bdc23f8cf2eeb793d6998a1. Independent pre-review: pre-review.md.
Scope is invented adapter/account conformance only; no scientific adoption,
source qualification or actual GP run. Exposed role abstains from ADR-454 and
same-rule successors. Existing frozen cohorts, roots and all thresholds stay.

Hypothesis: ADR-480 §2.5(c)/§2.6 refuse a still-trading OLD holding without
its closing June mark, even if a later ordinary gap step fills June flat and
the next formation omits it. Incoming-target exclusion alone is insufficient.

Exactly two configurations, fixed now, with no search or further variants:
- Old formation June 2012: X plus C00 through C18, equal weight. New formation
  June 2013: C00 through C18. All C marks are observed and flat each month
  through August 2013. X has observed flat monthly steps through May 2013.
- Missing-June witness: X has one ordinary May→July 2013 step of +20%, flagged
  gap, then a flat July→August step. No ending, acquisition or TerminalEvent.
- Observed-June control: X instead has May→June +20%, June→July zero, then
  July→August zero. Identical endpoints, but its June observation is explicitly
  invented; it is not a recovered estimate of the missing world's June price.

Use calendar month ends for this low-level contract witness; no actual exchange
calendar is loaded. Direct total_return_panel→annual_buy_and_hold_returns,
with those fixed schedules. Also measure carried_shares, with its unchanged 2%
cap: missing June is one of 240 old-year held member-months, below the cap.
Costs c=.001 per unit of one-way turnover, including entry and June rebalance.
Control June return oracle: .01 - .001*(2*.06/1.01).

Acceptance: missing-June case raises ValueError rather than accepting a computed
liquidation; control computes June oracle within 1e-14. Otherwise conformance
FAIL. evaluate_adr480's ValueError→NOT_RUN_INPUT catch is source-reviewed only;
no exact evaluator verdict is claimed without running it. No calibration,
formation/ranking, source tables, launcher, run_once or GP inputs are invoked.
Retain raw script, all results, source identity, intended red assertion and
independent reproduction. No repair is adopted by this study.

Selection accounting: two constructed configurations, zero market economic
trials, zero fitted/selected rules, zero new untouched market/OOS windows.
These dates and changes are fixture assignments only. A mismatch improves
account integrity evidence, never the alpha case or a market return estimate.
