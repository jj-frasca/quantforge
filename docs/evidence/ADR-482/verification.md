# ADR-482 publication verification

- Independent pre-execution approval preceded the sole fixed attempt; the original HOLD remains.
- Fixture RED: 2 missing-runner failures. Corrected tiny fixture tests: 2 pass.
- Driver RED: after resolving a sandbox refusal of own-child `ps`, 5 failures and 4 controls pass
  (missing resource reason / deadline helper). Corrected suite: 9 pass; independent reproduction 9 pass.
- Sole fixed six-cell attempt: exit 0, COMPLETE_GENERATED_ENVELOPE_ONLY. No cell was rerun.
- Independent result audit checked all 15 generated ZIPs, exact rows/identities/facts, manifests,
  source hashes and raw receipts without rerunning a measured cell.
- Foreground `make check-all`: exit 0. Backend lint/format/mypy and 19,428 tests passed in 354.09s,
  coverage 96.50%. Frontend lint/types and 784 tests in 66 files passed, statement coverage 97.9%,
  line coverage 98.57%.
- Gate log `/tmp/qf-w51-s22-capacity-check-all.log`, SHA-256 `9b2e9217c3b11aa57ab76d17e11060cdccf18bd54039b1d58418a5791dd389eb`.
- Post-gate rehash: every measured source pin unchanged; all three `evaluation/` receipts match
  the original attempt bytes exactly. The existing hook exclusion protects these raw bytes.
- Explicit-path hooks and final independent byte review precede staging. Fresh sync and exact
  hosted CI are verified after publication in the ignored running ledger.

Only generated software capacity is measured. The total-elapsed scalar was not persisted; child
wall sums are not whole-attempt time. Real decoded geometry, corpus capacity and designated-worker
resource quotas remain unqualified. Source/method acceptance, operational designation and freeze
remain prerequisites; the exposed role remains unable to adopt/run the GP successor. No actual
fundamental, price, rank, account, return or new OOS window was opened; alpha evidence is unchanged.
