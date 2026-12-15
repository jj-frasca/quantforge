# ADR-465: Observe discovery fundamentals coverage per invocation

- Status: Accepted
- Date: 2026-12-15
- Deciders: Codex autonomous session 5, ISO 2026-W51; independent research review
- Extends: ADR-017, ADR-029, ADR-031

## Context

QF-DAILY-FUNDAMENTAL-COVERAGE-01 reports 108 of 595 ordinary new records
without fundamentals or screen. The discovery wrapper converts ValueError and
OSError to None with a comment implying ETFs. That inference is unsupported:
missing identity, decoding errors and unavailable requests can reach this path.
The census is already complete; this decision does not repeat or explain it.

## Decision fixed before implementation or constructed runs

Add only a discovery-script observer. For each requested unique symbol, report
one terminal category: screened_pass or screened_fail from the actual returned
experiment's screen; unavailable if its provider observed OSError; unknown for
other reached cases without a returned screen; not_reached if that provider was
never invoked. Independently_verified_inapplicable stays explicitly zero: no
trusted instrument classifier exists here. A snapshot followed by search or
manifest failure is unknown, not a recorded screen verdict. Unavailable denotes
an observed exception boundary, not a proven HTTP/transport cause.

Print unique requested total, provider invocations, returned experiments and all
category counts after the hunt returns and before either normal/yield-refusal
exit. Counts concern one shell invocation, not combined retry passes or unique
programme trials. This exact path acquires datasets before fundamentals and has
no optional prefilters. No totals are promised after arbitrary termination.

Preserve provider exceptions/return values, actual search arguments, thresholds,
trial accounting, experiments and persistence byte semantics. No source, schema,
workflow, schedule, gate, strategy, or frozen evidence changes.

## Comparison, economics and acceptance

See the pre-outcome protocol in docs/evidence/FINDING-384/protocol.md. Fixed cases:
screen pass/fail, HTTP403/429, timeout, invalid payload, missingCIK, price-first
failure, valid snapshot followed by search failure, None return, duplicated
universe input and low-yield/green controls. Deny sockets. Exercise actual main
and universe orchestration, injecting external/expensive boundaries only.
Require exhaustive terminal totals and unchanged scientific outputs/exit status
against the parent. Never print raw exception/payload detail in the aggregate.

Zero new economic trials, no portfolio selection or fresh OOS window. Ordinary
10bp-per-turnover cost convention and all stored/frozen geometry remain. Success
is interpretable coverage receipts, not alpha or historical cause identification.

## Alternatives and reversal

An unchanged census is redundant. A new mandatory fundamentals veto changes the
gate without evidence and is excluded. Shared provider/model redesign is larger
than needed. Removing this script-local observer restores the old observability
gap without changing scientific formulas. Live effectiveness awaits a new
ordinary receipt; no dispatch or provider probe is authorized by this decision.
