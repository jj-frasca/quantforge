# ADR-524 — Reconcile unused revolver fees in a financing plan

- **Status** Accepted
- **Date** 2026-12-28
- **Deciders** Codex W53 session 2 after independent research review
- **Related** ADR-512 and [Finding 487](../findings/FINDING-487-blackbaud-buyback-financing.md)

## Context

A draw increases borrowing cost while potentially reducing the fee on unused
commitments. At $474.2m unused, even 25 basis points over 365 days on ACT/360
costs $1.202m before tax. With a 24.5% tax benefit the $0.907m difference
exceeds the ledger's $0.5m tolerance. This does not establish that any
published page omitted a fee.

## Options considered

Folding the fee into the loan rate keeps the old format but hides the
opposite effect of utilization on fees. A full daily credit schedule could
model changing balances but needs future draws and resets. Choose a fixed
scenario with a separately disclosed fee and explicit boundaries.

## Decision

An ADR-512 loan may carry one optional `commitment_fee` object. Use a
unique facility ID, dated source filed by the price date and a stated
fixed scenario. One drawn loan must represent the entire funded balance
of that facility. Require confirmation that the loan rate excludes the fee.
Set `other_usage` explicitly, including zero, for amounts such as letters
of credit that consume capacity. No letter-of-credit charge is modeled.

Subtract face principal and other usage from commitment in USD millions.
Refuse negative availability. Multiply unused capacity by the annual
decimal rate and actual covered days divided by the stated 360 or 365.
Count the price date and exclude the earlier of the forecast endpoint
and commitment expiry. Require commitment expiry to equal loan maturity.
Only a repayment with simultaneous termination can end coverage inside
the horizon. Decline in-horizon refinancing. Changing terms, multiple
draws on separate loan rows, undrawn facilities and replacement agreements
remain outside this model.

Divide the charge by forecast years and show the average annual pretax
fee separately. Include it once alongside net interest before applying
the plan tax rate and unchanged rounding test. Omission retains the old
result shape and calculation.

## Consequences

The read-only ledger command can reconcile a stated fixed funding plan.
The preparer must establish usage, fee basis, no double counting and the
source's applicability. The ledger cannot verify them against contracts.
No published assumptions, score definitions, held results or gates change.
Remove the optional object and its tests to reverse.
