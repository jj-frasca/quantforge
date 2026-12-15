# Independent final research review — FINDING-384

Decision: APPROVE ADR-465 and the bounded script-local coverage observer. No
blocking correctness or methodology concerns found. This is capability evidence,
not historical failure attribution or improved alpha evidence.

Reviewed the exact production diff, fixed protocol, ADR and constructed tests.
Independent scratch comparison first loaded parent `fb8c40495` directly from Git,
then exercised both parent and candidate real `main()` and real
`run_universe_hunt`. Eight cached experiments came from actual `run_search` on
invented data. Clock, datasets and report identities were shared within paired
comparisons. Sockets were denied. Both green and low-yield cases had identical
persisted experiment bytes, search kwargs and call sequences, old stdout after
removing only the new aggregate line, stderr and exit status (0 and 1).

The constructed cases covered screen pass/fail, HTTP 403/429, timeout, malformed
JSON, missing CIK, Pydantic validation failure, None, price-first failure and a
valid snapshot followed by search failure. Duplicate universe input remained
deduplicated. Each run made ten provider calls and nine search calls and retained
eight experiments. Terminal categories reconciled exactly:

- Green: 11 = 1 screened pass + 1 screened fail + 3 unavailable + 5 unknown +
  1 not reached.
- Low yield: 51 = the same reached categories + 41 not reached.
- Independently verified inapplicable remained zero.

The exact retained `check.py` was reviewed again after formatting/import cleanup
and explicit loop-local capture defaults, and replayed independently with:

```text
PYTHONPATH=backend backend/.venv/bin/python docs/evidence/FINDING-384/check.py
```

Replay exited 0 with both paired equivalence assertions passing and all counts
unchanged. Production script SHA-256 is
`8221acec36ec16445c5efb6a88b9e3268cfda9d0c7a6cedb1f443adf17c00055`;
retained harness SHA-256 is
`ffbe5714d5b0e46fe0eaa39104b1c60ea9a19b99a5b6268c6572a31e27d94740`.
The replay scratch receipt is at
`/var/folders/v9/33ly_cl50d90g4r3pr6pl_km0000gn/T/qf-f384-review-4ur30wcz/receipt.json`.
Its paired experiment-byte digest is
`05e31cc4ae435a76a3c9b14659d05dfde5f825f70b760a7c299c083ec63d27b7`.
Fresh actual searches create new UUIDs/timestamps, so this digest differs between
invocations. The scientific assertion is byte equality WITHIN each parent /
candidate comparison; neither replay is claimed to reproduce the saved
receipt's randomized byte digest exactly.

The independent focused test command
`PYTHONPATH=backend backend/.venv/bin/python -m pytest backend/tests/unit/test_daily_fundamental_coverage.py -q --no-cov`
completed with 2 passed and one existing AnyIO/Pytest deprecation warning.
`git diff --check` passed. Full foreground gates and publication CI remain the
root agent's responsibility and are not certified by these focused checks.

Unavailable means an observed OSError boundary, not a proven transport cause;
unknown never implies instrument inapplicability. A snapshot followed by later
failure is not a returned screen. Counts concern one shell invocation and do not
pool retries or establish independent economic trials. Zero economic trials,
no new OOS window, and no source, gate, cost or frozen-cohort changes occurred.
No actual generated data, provider, credentials, sealed material or economic
experiment was inspected or run by this reviewer.

## Final hook-format binding

The root pre-commit formatter subsequently wrapped three long statements only.
Independent inspection confirmed whitespace-only changes. The final retained
harness SHA-256 is
`f4c1811aa12e74715be652166c073ae0afeb099ed13215c958aad23f82643114`.
The earlier harness hash and replay receipt above remain historical receipts.
The final formatted artifact was independently replayed with the same command,
exited 0 and passed both paired equivalence cases with all counts unchanged.
Final replay scratch receipt:
`/var/folders/v9/33ly_cl50d90g4r3pr6pl_km0000gn/T/qf-f384-review-5_9u9ssk/receipt.json`.
Its within-pair experiment-byte SHA-256 is
`dade1fd4c4871209c4b7ab6e4686270cc83455191521f27738407726b02dadf9`;
the UUID/timestamp qualification above still applies. Production candidate hash
is unchanged. Final exact-artifact decision: APPROVE.
