# ADR-522 — Trace amortization behind the capital calculation

- **Status** Accepted for offline audit
- **Date** 2026-12-27 Pacific
- **Deciders** Codex session 16 after independent research review
- **Related** ADR-489, ADR-493, ADR-494, FINDING-420, FINDING-442

## Context

The [published correction](../evidence/FINDING-420/corrections.json)
documents two independent problems. Later filings changed a historical
amortization value and a fiscal transition left two months uncovered.
A list of distant year ends cannot identify the source chosen, distinguish
missing values from filed zeros, or show flows overlapping a boundary.

## Decision

Add a read-only `capital-amortization` command on one saved CompanyFacts
response. Keep the original capital command, rankings and published files
unchanged. Reuse the exact annual row selection and USD concept priority
of capital years. Retain period, tag, form, accession, filing date and
reported dollars for the selection and alternatives. Flag disagreements
on identical spans separately from alternative spans. Repeated disclosures
are evidence of what was filed, never additional charges.

For each start used in the capital table, count selected amortization
flows ending after that balance date through the final balance date.
An uncovered span can contain a filing omitted from the capital table.
Measure calendar coverage from the next day inclusive. Show gaps,
overlaps and any flow extending before the interval. Show excluded
short facts matching an entire gap without assuming they belong in
the calculation. Never prorate or automatically correct an amount.

This exposes the latest selection from supplied bytes. No historical
availability claim, filing cutoff, source acquisition, score, override
or approval of any other capital component. Automatically preferring
earlier values could undo legitimate restatements. A new selection
policy would require separate evidence.

## Acceptance before implementation

Synthetic CLI with the public correction's amounts. Require the $61.1m
selection and $83.4m alternative, May and June 2021 missing from annual
coverage, and $13.8m visible only if the excluded stub exists. Require
the same raw capital output before and after. Check zeros, missing facts,
overlap, 53-week years and leap days. No changes to the original study,
trading costs, return trials, holdout or alpha claims. Reverse by removing
the new command and tests and inlining the shared selector.
