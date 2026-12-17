# One ordinary publication: accounting and retained configuration novelty

Protocol: `pre-review.md`. Written finding:
[FINDING-388](../../findings/FINDING-388-ordinary-publication-accounting.md).
ADR-471's first-production cutoff observation was already published by its owner;
this evidence completes the distinct artifact/trial/configuration accounting.

Offline reproduction from the repository root:

```sh
backend/.venv/bin/python docs/evidence/FINDING-388/coverage.py.txt
PYTHONPATH=backend backend/.venv/bin/python docs/evidence/FINDING-388/reconcile.py.txt
backend/.venv/bin/python -m pytest docs/evidence/FINDING-386/test_receipts.py -q
```

The unchanged eight F386 parser tests accompany reuse. Recipes pin only this new
batch and reuse the F387 method. Neither executes an adapter, hunt, portfolio or
search. Git archives and full model annotation can take several minutes. Use the
project Python: system Python 3.9 cannot load the pinned source's type annotations.

`run.json`, `workflow.json` and `artifacts.json` retain authoritative public GitHub
metadata, formatted with final newlines before review. `run-extract.log` selects
checkout, terminal, artifact and publication lines from the original gh log;
`terminal-blocks.log` retains contiguous coverage-through-upload blocks. ANSI
escapes are removed. The full original scratch log's SHA256 is in `identity.json`.
UNKNOWN STEP is the gh renderer label, not missing checkout evidence: actual
`git log -1` output and authoritative job steps are checked separately.

`artifact-order.json` retains every ordered experiment ID. `artifact-payload-hashes.json`
was computed on the ten actually downloaded JSON files before reconstruction.
Publication Git rows reconstruct the exact payload bytes with
`json.dumps(rows, indent=2) + "\n"`; they must match those original hashes and
all added records. Outer ZIP digests remain separately in the API metadata.
No redundant generated records or raw prices are copied into this directory.

`coverage.json` retains per-pass categories and job/artifact identities.
`receipt.json` retains all publication/lifetime/configuration/ADR018 comparisons.
The pre-review, executed source blobs and before/after Git objects are pinned.
Independent reproduction and final post-hook file hashes travel with the finding.
Full local gate and exact hosted CI are recorded in the ignored session ledger.
This is production evidence, not a new economic experiment or improved alpha.
