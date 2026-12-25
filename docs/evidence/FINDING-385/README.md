# FINDING-385 evidence

All prices, books and curves in this packet are synthetic. No actual market
return or production book is included. This is a qualified implementation
characterization: read the finding and final-review.md for the warmup stamp
protocol deviation and post-observation checker correction.

- protocol.md and pre-review.md preceded constructed execution.
- run.py loads the two exact unmerged proposal sources from local Git, denies
  sockets, and exercises actual quality/scoring/persistence on invented inputs.
- result.json describes the first execution and binds exact source hashes.
- synthetic-artifacts.json.gz preserves all ten original synthetic observations:
  input CSVs, before/after books, receipts and stdout. Its decompressed JSON maps
  case/version to stdout and a file-name/text map. Original bytes are retained.
- check-before.py is the first, invalid secondary checker; it fails on the
  original result. It is retained as an audit record, not a valid acceptance test.
- check.py checks primary expectations and independently recomputes revised
  retained values from the original compressed artifact. Its correction is
  post-observation, not a new prospective acceptance criterion.
- final-review.md binds the final files and documents independent reproduction.

From the repository root, with the recorded local Git objects and project
Python3.12 environment:

```sh
backend/.venv/bin/python docs/evidence/FINDING-385/check.py docs/evidence/FINDING-385/result.json
PYTHONPATH=backend backend/.venv/bin/python docs/evidence/FINDING-385/run.py /tmp/NEW_UNIQUE_DIRECTORY
```

The second command reproduces only the SAME synthetic actual fixture, including
its documented timezone deviation. Do not treat it as a corrected geometry,
market study, provider request or permission to run the proposed live command.
UUIDs/check clocks/fixture Git commits vary across reproductions; input bytes,
curves, economic fields and case outcomes were independently compared exactly.

The fixture Git revision in each receipt describes invented state. The actual
science source is separately identified by former/revised proposal SHA and
shared module hashes. The launch/receipt clock is deliberately injected; the
outer result finished_at records the real harness completion clock. Both rows
of evidence remain qualified. Zero new economic trials or alpha measurements.
