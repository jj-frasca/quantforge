# ADR-526 — Apply confirmed forward splits before funding closing trades

- **Status** Accepted for prospective synthetic accounting
- **Date** 2026-12-28
- **Deciders** Codex W53 session 3 after independent research review
- **Related** ADR-475, ADR-520, ADR-521, ADR-525

## Context and options

A raw portfolio path needs to distinguish newly issued units from buys.
Restricting the calendar to companies without splits risks conditioning
selection on later events. Restating the entire history to ending units
simplifies arithmetic but changes earlier quantities and requires converting
every related trade and distribution. Apply explicit events as they occur
instead. This requires reliable evidence of the precise effective session.

## Decision

Opt in on each FundingPath. Before trading on the first session in new
units, multiply prior closing and settled units by the whole number of
new shares per old share. Require a ratio above one, an exact class match,
one split per nonopening session and unique event identities within each
class across splits and dividends. Refuse outstanding purchase deliveries
even if due that evening. Earlier net sale proceeds and dividend claims
are fixed dollars. Only the residual change trades, at the raw new price
and normal fees. All ordinary dividends use units at the preceding close.
Refuse a simultaneous dividend ex-date.

The caller verifies the effective session, raw basis, delivery before
trading and complete event coverage. No due bills, fractional settlements,
reverse splits, inferred events, adjusted prices or cross-class exchanges.
Month-level pointers cannot authorize a session. Preserve the single-class
command contract and all defaults. No frozen account or score changes.

## Comparison fixed before implementation

One invented June 3–7, 2024 path. Start with $1,001, pay 10 basis points
per trade side, buy 100 at $10 Monday, receive Tuesday. Compare a Wednesday
two-for-one split at $5 followed by a Thursday sale of 40 with holding
100 at $10 then selling 20. Require identical $1,001 minimum, no split
fee, 200 settled Wednesday, $199.80 proceeds usable only after Friday's
close and $999.80 final equity. Also require equivalence for integer ratios,
prior dollar claims, later distributions, same-day trades, funding order
and rejection of ambiguous events. Zero strategy trials, market observations
or holdout use. No alpha inference.

## Consequences

Prospective audits can retain positions across these actions. Unsupported
events require separate evidence and accounting before evaluation. Revert
the optional split input, its handling and tests together to reverse.
