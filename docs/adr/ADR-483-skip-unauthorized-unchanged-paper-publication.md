# ADR-483: Classify an unchanged paper publication without authorizing the broker

- **Status:** Accepted for the bounded operational status repair after independent research-expert
  pre-review APPROVE WITH CONDITIONS. No broker dispatch or economic experiment authorized.
- **Date:** 2026-12-19
- **Deciders:** Autonomous Codex W51 session 23
- **Related:** ADR-151/152/153/021; publication guard introduced in 3a5b1ca3d

## Context

Paper accrual 50455918832 completed successfully at d23720425. Its publication stage reports the
literal `no portfolio change` at 2026-12-19T06:44:45.4021378Z. The source publisher deliberately exits
zero without committing in that case. Automatic broker 50455999270 then failed its publication
check (`Missing, superseded or ambiguous publication`) before dependencies, credentials or broker
execution. The guard correctly refused authorization; the failure classification creates a false
operational alarm for this unchanged-HEAD case. No portfolio statistic was read for diagnosis.

## Hypothesis, comparison and acceptance before implementation

Compare the inherited changed-publication-only status contract with a separate non-authorizing
`NO_PUBLICATION` status. After all existing event, history and base-ancestry checks, zero matching
run/attempt markers plus exact HEAD equal to the source run's base may exit successfully only with
`authorized=false`. The committed book must have regular-file mode and the working book must be a
regular non-symlink file with identical committed bytes. This proves absent publication at that
HEAD; it does not attest that accrual ran correctly, prices were fresh or no trades remain.

Only the existing fully verified changed-book path may emit `authorized=true`. Preserve every
existing event, history, marker, message, path, blob and working-byte check in that path. All later
setup, dependency, broker, messaging and equity-write steps require manual dispatch OR that exact
true output, including steps using `always()`. Output-write failure must stop authorization.

TDD and final independent review must cover no-marker unchanged HEAD false output; dirty/symlink
books and output failures; unchanged book at an unrelated descendant still refuses; changed book
without proof and all existing malformed/duplicate/superseded/wrong-run/wrong-attempt refusals;
valid published, rebased and unrelated-descendant-of-publication true controls. Verify every later
step's condition. Exercise the actual unchanged source publisher command on invented Git books.

## Decision and alternatives

Adopt the narrow status split. Exact HEAD equality deliberately excludes no-publication triggers
followed by unrelated commits: they still refuse. This slice does not broaden to equal book blobs.
Do not treat missing proof as permission to reconcile. Do not create empty publication commits or
add a new artifact attestation protocol. The source publisher, schedules, manual recovery,
permissions and single writers stay unchanged. The historical failed run remains failed; do not
rerun or dispatch a broker to demonstrate recovery.

## Trial accounting, untouched geometry and costs

Zero economic experiments, strategy trials, selections or new evaluation windows. Synthetic Git
fixtures only. No market provider, credentials, actual archive/metadata, GP/rank/account/calibration,
sealed or interim payload is opened. No generated data JSON is authored. No financial threshold or
source policy changes. ADR-480 remains Proposed/unfrozen/unrun: its eligible owner's eventual single
180-month July 2011–June 2026 GP-top-quintile versus equal-weight comparison, 10 bp one-way turnover,
calibrated test and strict criteria require outside review, designated worker/canonical receipt,
actual geometry/resource qualification and accepted freeze. This exposed role continues abstaining.
ADR-482's six generated capacity cells stay closed/frozen. ADR-418/442/448 roots and dates stay fixed.

## Consequences and reversal

Automated broker authorization is unchanged: no verified publication means no automated broker.
The operational check can now distinguish absence at the exact unchanged HEAD from an invalid
changed publication. Alpha evidence is not improved. Revert the status split to restore the old
failure classification; retain every changed-book authorization check.
