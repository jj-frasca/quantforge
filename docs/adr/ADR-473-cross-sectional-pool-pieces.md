# ADR-473: Freeze the cross-sectional pool file and add each hunt as one piece

- **Status:** Proposed. Takes effect only if this pull request is merged
- **Date:** 2026-12-17
- **Deciders:** Dot or Joe. Prepared by autonomous Claude session 412, revised by sessions 413, 443 and 448 after Dot's reviews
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
9. **Every publication gets its own tag,** `refs/tags/xs-pool/NNNNN`, named after its newest piece.
   The commit and its tag are pushed together, both or neither, and no tag is ever moved. The workflow
   refuses to publish if tags exist and master has no seal, or if the tags cannot be read. A commit can
   delete pieces, but not tags. (Added 2026-12-23 with one tag for the first piece, and extended to
   every publication on 2026-12-24. Both came from Dot's reviews.)
10. **A seal without any listed piece is damage.** The seal is only written with a first piece, so an
    empty manifest means that pieces were lost. Before this, it read as the old pool with its lower
    trial count. (Added 2026-12-24. Dot found it and reproduced it.)
11. **A published pool only grows.** Before each push the workflow checks that the pool starts with
    every piece on master and every piece in the last tagged publication, and that the frozen file and
    the seal are the ones in that publication. So a hunt is refused if anyone replaced a piece, dropped
    the newest ones, started the pool again, or rewrote the frozen file and its seal together. Dot
    reproduced the last two against an earlier version. (Added 2026-12-24.)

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
- If one commit deletes both the folder and the seal, the next hunt is not published (decision 9). Until
  that commit is reverted, the API and local scripts still read the frozen records alone.
- The API and local scripts do not compare the pool with the tags. Only publishing does. If a commit
  drops the newest pieces, they read a lower trial count until it is reverted. A hunt that runs then is
  not published.
- Tags add up: about 100 a year. Someone who can delete tags can remove this protection.
- The tags do not protect against reverting the code alone. The old workflow does not look at them.
- The workflow's own check cannot stop other writers. If one changes the frozen file after the merge,
  master is damaged, every read raises, and hunts fail until that change is reverted.
- The checks detect accidents. They are not signatures and do not stop a deliberate edit.

## How to reverse

Before the first hunt after the merge, revert the merge commit.

After any hunt has published, **reverting the code alone is not safe, and nothing reports it.** The
old code reads only the frozen file, so it misses every later hunt and counts too few trials. Do it in
one commit, from a clean checkout of current master, with no hunt running. The parentheses and `set -e`
make the whole block stop at the first failure, before anything has changed if the export is too large:

```
(
set -e
(cd backend && PYTHONPATH=. uv run python scripts/cross_sectional_pool.py export \
    ../data/cross_sectional_pool.json /tmp/xs-export.json)
test "$(wc -c < /tmp/xs-export.json)" -lt 104857600 || { echo "STOP: too large for GitHub"; exit 1; }
tags="$(git ls-remote origin 'refs/tags/xs-pool/*')"
git revert --no-commit <merge commit>
git rm -rq data/cross_sectional_pool data/cross_sectional_pool.frozen.json
cp /tmp/xs-export.json data/cross_sectional_pool.json
git add data/cross_sectional_pool.json
git commit -m "revert: roll back ADR-473 and keep every hunt"
git push --atomic origin HEAD:master $(sed -n 's|.*refs/|:refs/|p' <<< "$tags")
)
```

The last line also removes the tags. If they stay, the old workflow is unaffected, but a later return to
pieces is refused until they are removed.

The export is the old format exactly, so this works only while it is under GitHub's limit: about three
hunts from the 96,714,660-byte pool of 2026-12-24. If the size check says STOP, stay on pieces or move
to another format.

`docs/evidence/ADR-473/rollback_rehearsal.py` rehearses the merge, two hunts, the rollback block above and the
next old-format hunt with both workflows' real publish scripts and a temporary remote. The rolled-back
pool equals, byte for byte, the file the old writer would have produced. A new-format hunt that
finishes after the rollback is refused and must be run again.
