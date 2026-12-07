# Fixed offline valuation-basis comparison

`contract.md` and both `prerun-*` reviews preceded the sole parent execution.
The complete fixed financial fields were written before execution. `executed-runner.txt` is
the byte-exact executed scratch runner, SHA256
85a8f796b25bf70ec7ef0c7bc7e7f01d9bbf564c5bf8cd9c6281b4ee52cce231.
`result.json` contains full inputs, both full outputs and seven source hashes;
SHA256 eadfa803c444a0839a7a44fba863dabda5eb0830e2cc95045443ca8a482e02b9.

Executed from quantforge-codex at152752000 before dependency-only rebase180d7df2f:
`PYTHONPATH=backend backend/.venv/bin/python /tmp/qf-w49-s2-valuation-run.py`.
The runner uses this session's absolute checkout and contract paths and exclusively
creates `/tmp/qf-w49-s2-valuation-result.json`; do not overwrite that receipt to
replay. The text artifact retains the captured runner bytes, including its original
formatting; review references to the original run.py identify those same bytes.
This package preserves the exact executed code rather than silently
rewriting its paths after exposure. It performs no HTTP and reads no generated
data. The financial histories are synthetic, not original filing content.

This is a source-contract evaluation, with assertions specified before execution;
there is no production implementation change or claimed TDD fix. No new runtime
tests or framework helpers are needed. Final independent result reviews and
foreground full-gate/publication receipts follow when complete.

`historical-route-review.md` retains the preceding independent integrated-route
assessment. It approves design work only, no new source/economic experiment.
Official SEC pages consulted were generic documentation, not issuer records or
market outcomes. Exact first-public availability is not made an impossible bar;
conservative historical assumptions must be declared. This does not repeat the
FSDS-alone assessment, score-vintage census or expired422 source cohort.

W50 session1 recovered this interrupted publication without rerunning the
comparison or acquiring sources. The independent recovery review rechecked saved
outputs, exact arithmetic and source identities and approved the limited finding.
`recovery-research-review.md` retains that review. Result and executed-runner hashes
above are unchanged. The two incidental correctness-property deadline failures
and narrowly reviewed repair are consolidated in FINDING-349.
Later peer ADR428/429 pricing changes are explicitly qualified in the finding;
this package does not replay or evaluate them. Recovery review approved that
historical scope before publication.
