# ADR-515 — Account for cash and liquidation in future long-only comparisons

- **Status** Accepted
- **Date** 2026-12-26
- **Deciders** Codex session 14 after independent research review
- **Related** ADR-417, ADR-499, ADR-506

## Context

A comparison with buy and hold needs the same opening capital, cash
convention and terminal sale on both sides. ADR-417 funds a single purchase
and sale. ADR-506 funds rebalancing but leaves uninvested cash flat and
ends at the last mark. A cash allocation can earn interest, change the next
trade and affect performance against a fully invested benchmark.

## Options considered

1. Change the historical batch engines. This would unify conventions but
   break replay of frozen studies.
2. Append a zero target to ADR-506. This prices liquidation but misses
   interest and its effect on the next trade.
3. Reuse the ADR-506 fee solver in a separate dated account. Chosen. It
   requires explicit cash returns and a second interface to maintain.

## Decision

For future research only, start with one unit of cash. Supply ordered
opening targets and closing simple total returns on the same assets.
Each close except the last is the next opening. A target must be known
before its interval. The caller owns source timing and calendar continuity.
Require returns for positive targets only and a cash series on all closes.
Reject missing held returns, leverage, short sales and continuation after
total loss. A final wipeout returns −100%.

At each opening let h be marked security weights and v the target weights
as fractions of post-fee wealth. Solve x + c Σ|x v − h| = 1 with the existing
solver, where c is a symmetric fee per dollar bought or sold in [0,1).
The function increases strictly since c Σv < 1. Invest x v, leaving
x(1 − Σv) in cash per unit of opening wealth. Apply the interval returns
and carry marked holdings into the next trade. Sell all remaining securities
once after the last return. Charge nothing to cash. Report dollar turnover
(buys plus sales), fees, exposure, gross wealth from the identical target
sequence without fees, and net drawdown including post-trade and sale marks.
Use the same account separately for a matched benchmark.

## Verification fixed before implementation

No market sample, optimization or new strategy trials. Synthetic two-period
all-in path, +20% then flat, 10 bp per side. Expect ADR-499's first mark
to exceed the funded mark by more than 1 bp of starting wealth. Require
the funded terminal result and fees to match ADR-417, verify positive
cash yield changes later turnover, and reconcile dollar flows and drawdown
within 1e-12 on ordinary synthetic examples. Reject look-ahead alignment
and missing selected payoffs. No empirical inference or historical rerun.

## Consequences and reversal

This is an accounting tool. It does not establish data rights, availability
at decision time, liquidity, an execution price or a strategy edge. Future
studies must independently fix their calendar, rates, source and comparison
before use. No existing consumer, frozen estimate, gate or order changes.
Remove the companion and its tests to reverse.
