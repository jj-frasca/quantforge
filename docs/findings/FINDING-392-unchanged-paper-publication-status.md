# FINDING-392: An unchanged paper book creates an unauthorized broker failure

- **Date:** 2026-12-19
- **Scope:** operational status; no economic experiment
- **Decision:** ADR-483

## Demonstrated cause

At d23720425, scheduled accrual 50455918832 completed successfully. Its publication stage printed
`no portfolio change` at 2026-12-19T06:44:45.4021378Z. Only this literal was extracted from the source
log; no performance output was inspected. The publisher exits zero without a receipt commit when
its book is unchanged. Broker 50455999270 then refused `Missing, superseded or ambiguous publication`.
Job metadata confirms setup, dependency sync, broker, messaging and equity publication were skipped.
This is correct refusal of broker authority and an unnecessarily red status for that exact case.
The existing synthetic tests deliberately expected no-change refusal; no bad broker action is shown.

## Bounded repair and comparison

After existing event/history/ancestry validation, zero matching run/attempt markers and exact
HEAD equal to the source base may return `NO_PUBLICATION` with `authorized=false`, after canonical
mode and committed/working byte checks. This is not proof that accrual executed correctly or no
trade is needed. Only the unchanged original verified-publication path emits `authorized=true`.
Every later step requires explicit true authorization or manual dispatch; `always()` branches also
retain successful verifier outcome. A failed output/step cannot enable setup. No source-publisher,
schedule, permission, single-writer, financial account or threshold change.

Synthetic comparison: initial new contract RED 7 failures / 18 controls passing, followed by 30
focused passing after implementation and two further boundary controls. An additional targeted
always-branch successful-outcome assertion failed before that condition was installed. Exact raw
receipts and independent reviews accompany ADR-483. The fixtures run the actual source publication
shell command and verifier in temporary invented Git repositories. No real book is edited.

## Limits and scientific interpretation

An unrelated descendant without publication still refuses: this repair intentionally requires
exact HEAD equality, not merely equal book blobs. Missing, malformed, duplicate, superseded,
wrong-run and wrong-attempt changed-book proofs still refuse. Manual recovery remains available,
but no dispatch or retry was performed. Historical run 50455999270 remains failed; local tests and
CI cannot demonstrate a new hosted paper execution.

All five scorecard Git objects equal session20's f750ee4a6 checkpoint. Reuse its identity/no-novelty
receipt; no unchanged study or scorecard was rerun. Zero new economic trials, selections or
untouched windows. Alpha evidence did not improve. Actual corpus geometry, designated-worker
scratch/descriptor/memory qualification, outside source/method review and accepted freeze still
block the proposed monthly route. ADR-482's generated receipt cannot qualify that corpus and
must not be rerun or extrapolated. The exposed Codex role still abstains from ADR-454/successor.

The next concrete economic comparison belongs to an eligible owner after those prerequisites:
ADR-480's fixed July 2011–June 2026 180-month GP top quintile versus matched equal weight at 10 bp
one-way turnover, unchanged calibrated test and strict conditions. This finding authorizes none
of it. Original ADR-418's sole February 11 UTC 2027 window and all other frozen roots/dates stay.
