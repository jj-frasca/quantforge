# ADR-516 — Separate trading dates from valuation dates

- **Status** Accepted
- **Date** 2026-12-26
- **Deciders** Codex session 14 after independent research review
- **Related** ADR-417, ADR-506, ADR-515

## Context and alternatives

ADR-515 treats every target row as an instruction to trade. A quarterly
decision marked daily needs a way to leave units unchanged between
decisions. Repeating weights trades back to target. Aggregating returns
to quarters hides intervening drawdowns. ADR-417 can hold an equal-dollar
book once, without later scheduled trades or cash yield. Existing frozen
accounts have their own formation and terminal-event rules.

## Decision

Add a prospective companion to ADR-515 with a full declared calendar and
a separately declared rebalance schedule. Require an initial trade decision,
exact ordered target dates, and a matching cash and asset return row at
every close. Subsequent trades follow that close's return and precede the
next. No target at final liquidation. The caller owns calendar completeness,
decision timing, asset identity and economic treatment of corporate actions.

Share the funded ledger. At a hold keep marked security dollars and cash,
charge zero and earn returns on those balances. Apply the same decisions
to a separate zero-fee account. Require payoffs while held, including
between decisions, and refuse continuation after total loss. Keep the
symmetric fee, exposure, drawdown and liquidation conventions of ADR-515.
No automatic delisting, reinvestment of sale proceeds or missing-price rule
beyond the caller's specified total returns and trades.

## Verification fixed before calculation

Synthetic only, zero strategy trials, no market samples or untouched holdout.
Start 50/50 in two assets. One doubles then halves and the other stays
flat. With 10 bp each side, expect resetting weights at the middle mark
to beat fixed units by more than ten percentage points on this specific
path. Require fixed units to match ADR-417 within 1e-12 on returns,
turnover, fees and drawdown, and all scheduled openings to match ADR-515.
Check cash accrual, a later switch, missing marks and decisions, loss and
terminal liquidation. No general direction of bias or alpha inference.

## Consequences

Future users must specify two calendars. This prevents a missing decision
from silently becoming a hold. No frozen account, gate, strategy or live
consumer changes. Revert the companion, shared ledger changes and tests
together to reverse.
