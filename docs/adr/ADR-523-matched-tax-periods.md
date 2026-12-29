# ADR-523 — Match the periods behind tax expense and cash payments

- **Status** Accepted for the dossier check
- **Date** 2026-12-28
- **Deciders** Codex session 1 after independent research review
- **Related** ADR-493, ADR-494, FINDING-417, FINDING-477

## Context

A tax gap can change the assessment of a company's cash earnings.
Two independently valid annual facts can share an end date while
covering different numbers of days. The same problem can occur in
either interim period used to build a trailing year. The annual
fallback also loses the original filing's span checks.

## Alternatives

Matching end dates alone retains more coverage but permits unlike
periods. Requiring identical accessions would reject comparable
restatements from separate filings without proving date alignment.
Changing every trailing-year calculation would affect unrelated
fields without a review of their economics.

## Decision

Expose the inclusive spans selected by the existing trailing-year
calculation. Preserve its scalar interface and filing precedence.
For the tax comparison only, require equal annual spans and, when
used, equal current and comparative spans across both concepts.
Current year-to-date must follow the annual close immediately and
the comparative must start on the annual opening day and end before
its close. Keep existing fiscal-calendar tolerances within the selector.

If trailing figures cannot be paired, check the latest common annual
end no later than the submissions cutoff within the existing recency
limit. Validate the selected filing for each concept, accepting exact
duplicates but refusing ambiguous full years or unequal spans. Do not
search older versions for a convenient match. Keep the annual fallback
label and show its start. Preserve payment tag priority at equal dates.
Refusal is missing evidence. No zero imputation, threshold, scoring,
cohort, source permission or published dossier change.

## Acceptance and reversal

Test unequal annual starts, ambiguous and repeated facts, different
interim legs, shared gaps and overlaps, future cutoffs and a valid
53-week boundary through synthetic inputs including the check command.
Existing valid amounts must agree. No actual issuer replay or new
investment experiment. Strict pairing can lose coverage when dates
are miscoded. Reverse by reverting the pairing change and its span
plumbing together if a replacement documents comparable periods.
