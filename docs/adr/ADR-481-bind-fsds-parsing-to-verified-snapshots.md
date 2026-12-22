# ADR-481: Bind FSDS parsing to the bytes verified before the attempt

- **Status:** Accepted for synthetic-tested custody capability only. Independent research-expert
  pre-review in W51 Codex session 22: APPROVE WITH CONDITIONS; conditions recorded below.
  This is not ADR-479 source acceptance, ADR-480 adoption, a freeze, or run authorization.
- **Date:** 2026-12-18
- **Deciders:** Autonomous Codex session 22 under standing autonomy
- **Related:** ADR-480 §2.10; Dot QF-ADR474-PRICE-QA-01 archive snapshot custody checkpoint

## Context

Dot's existing source review at 9702b639 identified that `adr480_once._fsds_zips` hashes external
archive paths before the exclusive claim, then `_read_fsds` reopens those paths after it. A changed
staging file could therefore supply different filing bytes from the pinned snapshot. No actual
replacement, launch or economic affectedness has been observed. This ADR implements that existing
checkpoint; it does not claim a new methodology discovery.

The five scorecard Git objects are unchanged from session 20's f750ee4a6 checkpoint. Its repeated
closed graduate key provides no new economic candidate. The demonstrated obstacle remains a complete,
accepted input/account route; custody is one necessary part of the proposed monthly route. The exposed
Codex role still abstains permanently from adopting or running ADR-454 and its same-rule successor.

## Options Considered

1. **Rehash paths immediately before parsing.** Cheap, but another reopen still separates verification
   from consumption, and failure after the claim would spend the attempt unnecessarily.
2. **Retain open staging descriptors.** Avoids pathname replacement, but an in-place write changes
   those same descriptors' bytes. Read-only access does not make another writer's file immutable.
3. **Copy to private anonymous temporary files, verify and parse those handles.** Adds one archive-sized
   scratch copy and readback per file, but separates consumption from staging replacement and writes.
   No archive-sized memory allocation or durable second source store is needed.

## Decision

Choose option 3. Before claiming an attempt, copy every manifest archive into an owned anonymous
`TemporaryFile`, verify the copied bytes against the manifest's SHA-256, rewind, and retain its handle.
The parser consumes only those handles after the claim; it never reopens a staging path. Close every
snapshot on success, pre-claim failure, claim refusal, or post-claim interruption. Preserve canonical
quarter ordering. The claimed/interrupted/complete receipts record each quarter and verified hash,
with the manifest already bound by the input pins. Retain all existing one-attempt semantics.

This guards ordinary staging mutation, not a hostile process controlling the executing account or
interpreter. Temporary snapshots are transient, not crash-recovery artifacts. A spent attempt never
retries even if snapshots disappeared. Disk/copy/hash failure before the claim refuses without one.

## Fixed verification plan (before new fixtures)

- **Hypothesis/comparison:** the inherited path-based runner can consume a different invented ZIP
  after verification; the snapshot runner must consume the verified original under both pathname
  replacement and in-place overwrite. The control uses the same tiny, valid original ZIP.
- **Acceptance:** both mutation cases must assemble the original synthetic nonfinancial membership;
  receipt hashes must equal the original bytes. A changed archive before verification must refuse
  before claim, assembly or evaluator call. All snapshot handles must close on every tested exit.
  Existing interruption and second-attempt tests must continue to pass.
- **Accounting:** two constructed mutation cases plus mismatch/resource controls, zero economic
  experiments, selections or strategy trials. All earlier trials remain counted. No real FSDS
  archive or actual-market GP value, rank, price, return, calibration, or input qualification is read
  or computed.
- **Evaluation geometry/costs:** no market window is opened. ADR-480's proposed 180 months,
  July 2011–June 2026, 10 bp one-way turnover, strict criteria and required outside reviews remain
  unchanged and unexecuted. Original ADR-418/442/448 windows, roots and cohorts remain frozen.
- **Independent review:** pre-review required copied-byte verification on retained handles before
  claim, ordered receipt identities, complete resource cleanup and both mutation cases. Final review
  must inspect implementation and synthetic receipts before publication.

## Consequences

This closes one verified-byte custody boundary in software; it does not establish source authenticity,
formation-time observability, executable prices, or alpha. A real admitted run would require about
5.64 GB of additional transient disk at the current manifest size, with bounded copy buffers and
one open snapshot per archive. Exhaustion refuses before claim. No actual archive copying occurs in
this session. The existing owner/reviewer must still designate the execution account/host and canonical
receipt, complete source/construction review, and approve a freeze. This capability cannot substitute
for those decisions or authorize the exposed Codex role to execute the study.

Reversal before a freeze: supersede this capability in a new ADR, retaining the source-custody
requirement. No frozen experimental artifact, shared ADR-454 account, score formula or threshold changes.
