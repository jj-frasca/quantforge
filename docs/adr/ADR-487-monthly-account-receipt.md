# ADR-487 — Preserve monthly account economics in the single receipt

Accepted for synthetic implementation only, 2026-12-22. ADR-480 remains proposed.

## Decision before tests

ADR-480 §1 inherits ADR-454 §9. A completed comparison must let the reader
distinguish gross performance from costs and see both legs' drawdowns.
At 19d950821 the single receipt loses these quantities. A second run to
reconstruct them would violate the attempt limit.

Record the existing account's gross return, forced one-way turnover before
rebalancing, and total one-way turnover after it, optionally, in the original
loop. Do not repeat the trades, reconstruct turnover by dividing cost differences,
or change summation order. Only the primary monthly comparison requests this
trace. Report each leg's arithmetic annual gross and net mean (12 times monthly),
net month-end maximum drawdown (signed, initial wealth 1), target counts and
total turnover on each formation date. Report nonzero forced turnover by event date (zero proceeds can leave no entry),
including reinvestment if any. On formation dates it is a subset of total,
never added twice. Include initial entry turnover separately identifiable by
date, outside the return window. No final rebalance. No economics on refusals.

## Scope and acceptance

Independent research-expert pre-review approved this limited observation
before implementation. Test invented paths against hand arithmetic and
unchanged unobserved account returns, including simultaneous events, sale
to cash, initial loss, final June and serialization. Require both legs, the
active mean identity and unchanged existing verdict tests. No new economic
hypothesis, selection, trial, source, calibration or untouched window.
The draft comparison stays GP/A top quintile versus eligible EW, July 2011
through June 2026, 180 monthly returns at 10 bp one-way, descriptive 25/50 bp.
The calibrated one-sided p < .05 and three strict Sharpe conditions stay.
No outside approval, adoption, freeze or run. Revert the optional trace and
additive fields before freeze to reverse, reopening the missing evidence.
