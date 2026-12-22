# ADR-483 operational evidence

ADR-483 and FINDING-392 record the hypothesis, narrow comparison, acceptance and limits.
`observations.json` is an explicitly extracted observation from source/broker run metadata and
one literal no-change log marker; it is not a raw GitHub API response or paper performance report.

`evaluation/` preserves original local receipts byte-for-byte:

- `qf-w51-s23-independent-review.md`: pre-implementation independent conditions and research stop.
- `qf-w51-s23-publication-red.log`: initial test-first 7 failures / 18 passing controls.
- `qf-w51-s23-always-red.log`: additional successful-outcome requirement fails before its patch.
- `qf-w51-s23-publication-green.log`: parent 30 passing focused checks before final always refinement.
- `qf-w51-s23-independent-focused.log`: stable final independent 30-pass run.
- `qf-w51-s23-final-review.md`: exact four-file source/ADR SHA-256 approval, including disclosure
  of an earlier overlapping-edit review invocation that was not counted as stable verification.
- `qf-w51-s23-doc-review.md`: finding/cold-memory and original seven evidence-copy hashes.
- `qf-w51-s23-state-receipt.json`: pre-repair Git-object identity and absent-pin/root checks;
  this historical checkpoint is not the final post-publication state.

Full gate verification is recorded separately in `verification.json` after the foreground gate
terminates. Hosted CI and final Git synchronization are tracked in the session ledger. Neither
local checks nor hosted CI demonstrate an actual future paper-broker run. Historical failed run
50455999270 was not retried. No market provider, credentials, orders, actual archive metadata,
GP/rank/account/calibration or sealed/interim payload was opened. Generated data were not edited.
Alpha evidence did not improve; zero new economic trials or windows.
