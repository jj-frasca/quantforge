# Publication verification

- Base: 9702b639136163b836da76625514809901bfb06f.
- RED: new assertions against inherited production code, exit 1: 3 failed, 1 control passed.
- GREEN: 28 focused tests passed; independent reproduction also 28 passed.
- Backend-context `uv run mypy app/research/cross_sectional/adr480_once.py`: exit 0.
- Foreground `make check-all`: exit 0. 19,419 backend tests passed in 369.00s,
  coverage 96.50%; backend Ruff/format/mypy (256 source files) passed.
  Frontend eslint/tsc and 784 tests in 66 files passed; statement coverage 97.9%,
  line coverage 98.57%.
- Full gate log retained locally: `/tmp/qf-w51-s22-check-all.log`.
- All-file pre-commit hooks passed. Explicit changed-path hooks and final byte review
  precede staging/publication; hosted CI is checked after publication. The first explicit-path
  hook normalized trailing spaces in red.txt only; the original local log is retained.
  No code, assertion, result or reviewed ADR byte changed.

Initial sandbox cache refusal was resolved by scoped escalation. An initial mypy command from
repository root used the wrong config and reported missing third-party stubs; the correct backend
command and the full project gate passed. No configuration or threshold was weakened.

The gate log's SHA-256 is `f470cd2624bf84f1661ae94a90f4b6aa144afe1e590898cd38a86c48236deeb5`.
These are software checks, not economics, source qualification or an actual study verdict.
