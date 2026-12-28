# ADR-525 — Audit simultaneous trades against one cash balance

- **Status** Accepted for prospective synthetic accounting
- **Date** 2026-12-28
- **Deciders** Codex W53 session 2 after independent research review
- **Related** ADR-515, ADR-516, ADR-520, ADR-521

## Context and options

An equal-weight portfolio can replace a company while keeping other
holdings. Checking each class with the entire cash balance reuses the
same money. Permanent allocations to separate accounts avoid that error
but strand cash after a sale. Netting all trades at a close is simpler
but spends unconfirmed proceeds. Use one pool with explicit settlements.

## Decision

For a fixed position path, reuse ADR-521's raw USD prices, dated trades,
confirmed deliveries, ordinary dividends and fees per traded dollar.
Use one ordered calendar, one unique stable identifier per class and one
positive opening cash balance. Event IDs are local to a class. Preserve
independent delivery and sale claims. A security cannot deliver another
security's units. Reject missing trades, invalid dates and sales of
unsettled units even when cash is ample. Assume complete inputs and
no unresolved opening claims. No borrowing, automatic liquidation,
cash interest, adjusted returns, split events or broker assumptions.

At each close, reserve all purchases with fees before releasing any
credits. Sum net settled sales and actual dividend receipts only after
that test. Mark holdings plus unsettled sale proceeds and dividends
receivable plus available cash. Require exact decimal arithmetic. The
minimum opening cash for the path is the largest cumulative purchase
cost less credits released strictly before that close, floored at zero.
It is a retrospective funding diagnostic. Never use it to size orders
or change the starting capital in a performance comparison.

## Verification fixed before implementation

One synthetic comparison, June 3–7, 2024. All prices $10, fee 10 bp on
each side, opening cash $1,001. Buy 50 each of A and B on Monday, settle
Tuesday, keep B, sell A Wednesday, settle Thursday. Buy 49 C with no
confirmed delivery. Hypothesis: independent audits pass when each gets
$1,001 but shared funding fails on Wednesday and Thursday. Require both
paths to need $1,491.49. Friday must need $1,001 and end at $9.01 cash
and $999.01 equity. Require exact order invariance, single-class parity,
one-cent shortfall rejection, separate share delivery, unknown and late
credits, overlapping settlements and unchanged prefixes. No market
sample, selection, holdout, strategy trials or investment inference.

## Consequences

The audit evaluates declared units, without picking replacement dates
or verifying sources. Each class needs a full path and separate rights
and settlement evidence. Frozen accounts stay unchanged. Remove the
portfolio entry points and their tests to reverse.
