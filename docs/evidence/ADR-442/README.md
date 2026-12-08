# ADR-442 sealed cohort

`cohort.json.gz` was written once by `backend/scripts/seal_second_prospective.py`. It is an
exclusive write: the script refuses to overwrite.

- **Artifact SHA-256:** `7116e9e4c932e959699cccd2c79a3ee41d6214b73b661772d7a55d4c0735bbc1`
- **Sealed at:** 2026-12-08T03:26:16Z. The deadline was 2026-12-14T14:30Z.
- **Publication:** commit `9ccb80854`, with push-triggered CI run 47979643091 green on
  2026-12-08, before the deadline.
- **Protocol:** ADR-442 at commit `a51db7eb1`. Its SHA-256 is inside the artifact.
- **Pool:** `bd932a921ab99b656f74cec4aea78ef8a9e9247c`, published by fundamental-sweep run
  47975751113.
  - `ca6cee1f7` from run 47967541171 was refused under amendment 1, because 45 roster rows were
    unpriced.
  - `data/fundamentals_pool.json` SHA-256:
    `0759d747223d12ae8eefd6744676862e6fcb23173487dac2baa636c5a5cac88f`
  - `data/universes/sp500.txt` SHA-256:
    `ee973b82b0fba4471d6c248330929dfc0c8e4589aeb3e0cea678c1e042b38040`
- **Counts:** 468 eligible and 94 selected (ceil(468/5)). 59 of the selected symbols are also in
  ADR-418's 83-name selection. This is descriptive only: the cohorts are never pooled.
- **Geometry:**
  - entry at the 2026-12-14 close (21:00Z);
  - exit at the 2027-03-17 close (20:00Z, EDT);
  - 64 date labels;
  - one evaluation window, [2027-03-18T00:00Z, 2027-03-19T00:00Z).
- **No prices were acquired at sealing.** The seal module imports no price source, and a test
  enforces this.

**Before the window opens**, the evaluator needs its own ADR. Its TDD tests and independent
research and data reviews must cover:
- the source-policy path list, with hashes read via `git show a51db7eb1:path`;
- date labels across the 2027-03-14 DST change;
- the attempt root `/tmp/qf-adr442-prospective-20261214-20270317`, which must not be created
  earlier.
