# ADR-519 — Match each benchmark month to a declared, available close

- **Status** Accepted for synthetic verification, 2026-12-26 Pacific
- **Deciders** Codex session 15 after independent research review
- **Related** ADR-013, ADR-170, ADR-172, ADR-230, ADR-231, ADR-515, ADR-516

## Context

The research helper in `lab/sp500.py` takes the last nonmissing observation
in each represented month. A partial month can then look complete, and an
absent month can combine two intervals. This matters when a small excess
return over the S&P 500 determines whether to investigate an idea.

## Alternatives

1. Keep grouping observed dates. This lacks an independent expected endpoint.
2. Require the last calendar weekday. Holidays, exceptional closures and early
   closes make that an unreliable exchange schedule.
3. Accept a separately specified monthly close schedule and per-mark
   availability cutoffs. Chosen. The caller must supply defensible dates and
   verify the source, currency and gross total-return convention separately.

## Decision

For prospective evaluation only, require one opening mark plus one for
each consecutive local calendar month, with an independently supplied
exchange close instant for each. Use America/New_York to assign months
and timezone-aware UTC instants for comparison. The caller supplies the
exchange schedule, including short days and exceptional closures. Require
an exact ordered match between expected and submitted close timestamps,
strictly positive finite gross total-return levels, and knowledge of each
level at its own deadline. Require close ≤ delivery ≤ deadline ≤ evaluation
as-of. Deadlines must increase and precede the next close. The reporting
deadline does not imply that the closing level was tradable at that price.

Use the same instant grid for each ADR-516 account. Report the gross index
and a hypothetical funded buy-and-hold proxy separately. Compare net
strategy wealth with each, including entry and sale, and expose monthly
net differences for verification. No extra interval for fees. No data
fetch, authorization decision, live consumer or change to a frozen study.

## Fixed comparison before calculation

Synthetic only. Start at 100. A strategy ends at 102. The benchmark
prints 100 on the penultimate day and 104 at the final close. Assume
10 bp per dollar bought or sold, with entry and liquidation funded on
both sides. Hypothesis: omitting the last observation reverses the sign
of the comparison under last-observed aggregation. Require a positive
apparent net gap and a negative correctly matched net gap. The new path
must reject the truncated feed. Verify matched accounts have zero active
return, with terminal wealth equal to gross growth times 0.999 / 1.001
within 1e−12. Include late delivery, holidays, an early close, daylight
saving, gaps, duplicates and an incomplete last month.

One accounting comparison, no selection, strategy trials, market outcomes
or statistical holdout. Retire the prospective helper and its tests to
reverse. No inferred permission to use any index or data source.
