# One ordinary post-repair discovery receipt evaluation

Fixed scope and qualifications: `pre-review.md`. Finding: ../../findings/FINDING-387-ordinary-post-repair-discovery-receipts.md.

From the repository root, offline:

```sh
backend/.venv/bin/python docs/evidence/FINDING-387/coverage.py.txt
PYTHONPATH=backend backend/.venv/bin/python docs/evidence/FINDING-387/reconcile.py.txt
backend/.venv/bin/python -m pytest docs/evidence/FINDING-386/test_receipts.py -q
```

The unchanged eight F386 parser tests accompany reuse, not a new production
implementation. The two research recipes assert exact raw receipts and Git-derived
accounting; no adapter, hunt, portfolio or search executes. Reconciliation loads
historical Git rows, validates models and calls the read-only leaderboard
annotation. This can take a few minutes. `.py.txt` files are executable Python
research recipes, outside application sources and deployment.

`run.json`, `workflow.json` and `artifacts.json` preserve authoritative existing
GitHub metadata. Commit hooks normalized the final newline of `workflow.json`
and `artifacts.json`; JSON values are unchanged. `run-extract.log` keeps exact selected log lines after ANSI-color
removal; `terminal-blocks.log` keeps contiguous coverage-to-upload blocks. Full
original log remains in scratch; its SHA-256 is in `identity.json`. UNKNOWN STEP
is the gh log renderer's label: checkout proof uses actual git-log output, and
step outcomes use separately retained authoritative job metadata.

`receipt.json` retains pool/lifetime/novelty and original artifact JSON hashes;
`coverage.json` retains each shell pass and its job/artifact ID. `artifact-order.json`
fixes every ordered artifact experiment ID. The exact published Git rows reproduce
all original artifact JSON bytes as `json.dumps(rows, indent=2) + "\n"`; their hashes
must match. ZIP hashes in the artifact API describe the outer ZIP, not those JSON
bytes. No raw prices or redundant generated pool files are copied here.

`identity.json` pins source blobs, publication objects and pre-review hash.
Final independent review and audit are retained alongside these files. Full local
gate and exact hosted CI are recorded in the ignored session ledger. This is
production observation, not a new economic test or alpha evidence.
