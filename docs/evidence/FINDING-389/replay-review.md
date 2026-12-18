# FINDING-389 pinned replay independent review

Decision: APPROVE the narrow two-path reproduction correction. This review does
not erase the earlier publication-order verification gap, certify the running
fullgate/CI, or adopt/execute the GP study.

Reviewed replay_pinned.py and the finding-only diff. The wrapper has a constant
reviewed revision3ab8f9dcaed720afd67c6c4f66bae0e50c09ade1 and explicit nine-path
allowlist: three pure runtime modules, two documentary source-hash inputs, and
four package initializer files. It obtains their original bytes using read-only
Git show, writes them only into a new TemporaryDirectory, overrides PYTHONPATH
to that directory's backend, and invokes the unchanged witness with the same
project interpreter. The temporary path is unrelated to any frozen study root.
No market/GP/source payload path or provider operation is present.

Independent execution: normal pinned replay exited0 and its JSON matched the
retained original receipt exactly. --require-conformance exited1 at the exact
intended June-fallback contract assertion. Hashes of original witness, receipt,
three working-tree source modules, ADR480 and its implementation record were
identical before and after both calls. No code/protocol bytes or frozen source
root were changed by this review or wrapper.

The finding accurately explains original-revision replay versus direct current-
source invocation and instructs never to overwrite the historical receipt after
later implementation changes. The numerical mechanism and evidence remain the
original synthetic observation, not an observation of current source or actual
GP economics. No alpha conclusion changes.

## Reviewed changed-path SHA256

- `28796c1c3f2bb0fae9bbe192738a571b98e102ab6ace8dbc86afc368d8b0a77a`  `docs/evidence/FINDING-389/replay_pinned.py`
- `63572c0651f6298ec6e205ee8576cf7ba39e4773dcf89728446c29e6efd9bd88`  `docs/findings/FINDING-389-june-fallback-account-timing.md`
