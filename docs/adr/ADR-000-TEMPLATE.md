# ADR-NNN: <short decision title>

- **Status**: Proposed | Accepted | Superseded by ADR-XXX
- **Date**: YYYY-MM-DD
- **Deciders**: <names>

## Context
What forces are at play? The technical, business, and project constraints that make a
decision necessary. State the problem, not the solution. (No empty sections.)

## Options Considered
List the real alternatives. Each option gets explicit pros AND cons — an option with no
cons wasn't seriously considered.

1. **<Option A>**
   - Pro: ...
   - Con: ...
2. **<Option B>**
   - Pro: ...
   - Con: ...

## Decision
The option chosen, stated plainly. One paragraph. Include the key parameters/constraints
the decision fixes.

## Consequences
What becomes easier and what becomes harder as a result. Include obligations this decision
imposes on future work (e.g. mandatory query filters, invariants, things that are now bugs).
Consequences must not be empty — every decision has trade-offs.

## ADR-448 classification (required if this changes the fundamentals pool's scores)
Until 2028-12-15, the ADR-448 cohort series is live. Any change to what `quality_score`,
`value_score` or `combined_score` contain must state one of the following:
- **data-correctness**: parsing, period or tag selection, identity, units, price coverage, or a
  guard on a detected data defect. The series continues.
- **spec change**: a formula, weight, leg, component or scope change. It **ends** the series
  (`ENDED_BY_SPEC_CHANGE`).

It must also state that it cites no return from the ADR-418, ADR-442 or ADR-448 cohorts.

---
*ADRs are immutable (CLAUDE.md rule, ARCHITECTURE.md §2.3). To change a decision, write a
new ADR that supersedes this one; never edit an accepted ADR.*
