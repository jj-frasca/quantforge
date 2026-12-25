# ADR-491 — Show trading costs separately on company valuations

- **Status** Accepted
- **Date** 2026-12-23
- **Deciders** Codex session 13 following independent research review

## Context

The Crocs dossier and FINDING-410 each translate ADR-489 gross results
into net annual returns by hand. A purchase fee raises the capital needed,
whereas a sale fee reduces proceeds. Subtracting both rates each year
would overcharge a multi-year holding. ADR-490 protects existing outputs.

## Options considered

1. Keep individual worksheets. They allow custom cost models but require
   repeated verification of fee timing and price conventions.
2. Add fees to saved results. This keeps one format for future studies
   but breaks exact replay of published cases.
3. Print a separate calculation. It preserves replay and makes both rates
   explicit but requires the author to record the invocation. Chosen.

## Decision

Add a read-only `net` command for one dossier input. Require explicit buy
and sale costs in basis points, finite and each in [0, 10000). For entry
price P, terminal value per share V, holding years n and fractional rates
b and s, annualize V(1−s) / [P(1+b)]. For either assumed net hurdle h the
quoted price ceiling is V(1−s) / [(1+b)(1+h)^n]. Report net annual return
minus the assumed net index rate as an arithmetic difference. Apply no
additional index fee. Preserve gross calculations and published files.

## Consequences

One funded purchase and one liquidation are reproducible without assuming
a default spread. Zero terminal value means total loss and no positive
entry price meets either hurdle. This model omits investor taxes, interim
payouts and changes to positions. Inputs remain analyst assumptions.
There is no new trading rule, ranking, trial, pool score or order.
Reversal removes the command and leaves all ADR-489 records usable.
