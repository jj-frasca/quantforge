# ADR-521 — Check purchase funding against confirmed cash

- **Status** Accepted for synthetic accounting checks
- **Date** 2026-12-27 Pacific
- **Deciders** Codex session 16 after independent research review
- **Related** ADR-007, ADR-515, ADR-516, ADR-520, FINDING-448, FINDING-453

## Context

The funded return account takes total returns. It cannot tell whether
a distribution has been credited. The dividend ledger tracks claims
but takes positions as given. A position path can therefore balance
at every mark while calling for an unfunded purchase.

## Decision

Audit an explicit single-class path independently of the strategy
engine. Start flat with positive USD cash. Require one raw closing
price and closing quantity per supplied session. Treat a change as
one net trade at that close. Charge a symmetric fee on traded value.
Run ADR-520 on the same quantities. Its source and share-basis limits
apply. Never combine these dividends with adjusted returns.

Use only prior closing available cash and settled units. Reserve the
full purchase including costs immediately, with reserved cash offset
by the purchase payable. Mark units on trade date. Sale proceeds net
of costs are a claim until settlement. Each trade has a separate
confirmed later settlement session or an explicit unknown. At the end
of each session release confirmed units, net proceeds and dividend
credits for use next session. Retain unmatched claims and unsettled
units through the horizon. No borrowing, short sales, automatic sale,
interest, tax or intraday crossing. These are conservative audit
assumptions. They do not describe a broker's rules.

Entitlements follow prior trade-date units even before delivery. Assume
valid executions without failed trades or disputed rights. A settlement
beyond the last mark remains pending and its calendar is unchecked.

The caller supplies independent calendars, complete trades and verified
events. Refuse missing dates and unsupported funding. Do not infer
settlement from the calendar or use future confirmations for decisions.
Alternative approaches that spend economic equity or credit sales
immediately cannot reveal the funding gap. Keep the vectorized engine
and existing studies unchanged.

## Verification fixed before implementation

Synthetic only. Start with $1,001 and buy 100 shares at $10 at the first
close. Settle at the second close. Sell all at $9 on the third close,
the ex-date of a $1 regular dividend. Settle the sale at close four.
Credit the dividend at close five. Hold the price at $9. Fees are
10 bp each way. Hypothesis: buying 100 shares at close five is short
$1.80 despite $999.10 of equity. Require refusal then and acceptance
at close six with $98.20 cash and $998.20 equity. Also verify unpaid
claims, unsettled sales and buys, exact mark-to-market changes, and
agreement with the dividend ledger. No market inputs, selection,
strategy trials, holdout or inference about alpha.

Remove this audit and its tests to reverse.
