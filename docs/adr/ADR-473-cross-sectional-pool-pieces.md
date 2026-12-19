# ADR-473: Freeze the cross-sectional pool file and add each hunt as one piece

- **Status:** Proposed. Takes effect only if this pull request is merged
- **Date:** 2026-12-17
- **Deciders:** Dot or Joe. Prepared by autonomous Claude session 412, revised by session 413 after Dot's review
- **Trigger:** QF-XS-POOL-CAPACITY-01
- **Related:** ADR-024, ADR-030 (single writer), ADR-032 (partitioned research pool), ADR-426 (compact JSON)

## Context

`data/cross_sectional_pool.json` is 92,202,648 bytes. GitHub refuses files over 104,857,600. Each of
the last twelve hunts added about 2.25 MB, so five more fit and the sixth does not. Its nominal slot
is 2027-01-06. From then on every hunt would run but fail to publish.

The file holds 48 experiments, and 99% of its bytes are their data quality reports. The newest record
is 2.26 MB of JSON, or 98 KB with gzip. The largest is 17.3 MB, or 0.7 MB.

| User of the pool | How it uses it | Change |
|---|---|---|
| `scripts/cross_sectional_hunt.py` | Writer. Reads the prior trial count, appends one record | New store class |
| `.github/workflows/cross-sectional-hunt.yml` | Commits and pushes the file | Verifies, then publishes the folder |
| `app/api/v1/cross_sectional.py` | Reads all records, serves the newest | New store class, same response |
| `scripts/cross_sectional_forward.py` | Reads graduates. No workflow runs it | New store class |
| Frontend | Uses the API only | None |
| `scripts/published_quality_value_study.py` | Hashed the raw file once (ADR-417, finished) | None. It refuses to run again |

## Decision

1. **The existing file is frozen.** It stays where it is, byte for byte, and is never written again.
2. **Each later hunt adds `data/cross_sectional_pool/NNNNN-<experiment id>.json.gz`.** A piece is never
   rewritten. `manifest.json` in the same folder lists the pieces in order with their sha256 and
   cumulative trial count.
3. **The first hunt after the merge also writes `data/cross_sectional_pool.frozen.json`,** the seal. It
   holds the frozen file's sha256 and record count, sits outside the folder and never changes. With no
   seal and no folder, the pool is the old single file, as it is today. Once the seal exists, a missing
   or empty folder is an error.
4. **Any disagreement raises.** That covers a missing, extra, altered, repeated or reordered piece, a
   missing manifest, folder or seal, a changed frozen file, and a trial count that falls. Reading such
   a pool as smaller would lower the trial count behind the next search's MinTRL bar.
5. **The manifest is written last,** and every write goes through a temporary file. If a write fails,
   the new files are removed. If the process is killed partway, the next read reports the mismatch and
   nothing is published, so `origin/master` keeps the previous pool.
6. **A piece over 50 MB is refused** before anything is written.
7. **The workflow checks the exact commit it pushes.** Each attempt rebases onto the current master,
   extracts the pool from the rebased commit, verifies it, and pushes that commit by its id. If master
   moves again, the push is rejected and the next attempt starts over. A failed rebase is aborted and
   the job fails without pushing.
8. **The Slack report is sent after the push** and says either `published as <commit>`, that there was
   nothing to publish, or `NOT PUBLISHED` with the reason.

## Evidence

Run offline on the real pool at `4eec2acde`:

- The first 36 records were frozen and the last 12 hunts replayed through the new store. Its export
  equalled the published file byte for byte. Every field, the order and the trial count before each
  hunt also matched, and the API response was identical.
- With the whole real file frozen and one synthetic hunt added, the file was unchanged and the next
  prior was the new count.
- Dot's review (2026-12-17) found that a clean rebase could combine a new piece with another writer's
  change to the frozen file, and that the result was pushed. The workflow's script now refuses that
  case, whether the other change lands before the publish step or while the commit is being checked.
  With the new check removed, the regression tests fail. An unrelated upstream commit still publishes.
- The 12 pieces took 1.2 MB in total. At two hunts a week that is about 10 MB a year, and no single
  file grows except the manifest, by about 200 bytes per hunt.

Tests damage the pool in fifteen ways and expect a refusal each time. Others run the workflow's real
publish script against a temporary git remote. The scheduled workflow itself has not been run.

## Alternatives considered

- **One gzip file.** It would be about 4 MB now and simpler to read. Every hunt would rewrite all of it,
  and git stores compressed files poorly as differences, so history could grow by up to 4 MB a hunt
  instead of 0.1 MB. It also leaves one file that a bad write can damage entirely.
- **Split the existing records into pieces too.** More uniform, but it moves 48 published records for
  no gain in capacity, and loses the bytes other tools may have hashed.
- **Drop or shorten the quality reports.** Deletes part of the record. Not allowed.
- **Git LFS or a database.** A new service, with possible cost.

## Limits

- A tool that opens `cross_sectional_pool.json` directly will keep working and will silently miss every
  hunt after the merge. Use the store, or `cross_sectional_pool.py export`.
- If the folder and the seal both disappear, the pool reads as the frozen records alone. A manifest
  rolled back together with its newest pieces also reads as valid. Either takes a commit that removes
  several files consistently.
- The workflow's own check cannot stop other writers. If one changes the frozen file after the merge,
  master is damaged, every read raises, and hunts fail until that change is reverted.
- The checks detect accidents. They are not signatures and do not stop a deliberate edit.

## How to reverse

Before the first hunt after the merge, revert the commit. Later, export the pool, replace the single
file with the result, delete the folder and the seal, and revert the code. The export is the old format exactly, so
this only works while the result is under 100 MB, which is about five hunts. After that, stay on
pieces or move to another format.
