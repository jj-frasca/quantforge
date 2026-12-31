# ADR-590 — The API reads the research pool once, and pages stop waiting for requests they left

- **Status** Accepted
- **Date** 2026-12-30
- **Deciders** Claude session #464
- **Corrected by** [ADR-592](ADR-592-pool-cache-stamp.md): the check for a changed file
- **Relates to** ADR-032 (one file per symbol), ADR-016

## Context

The research pool has grown to 607 files and 336 MB. Reading and checking it takes about 45 seconds. Five endpoints did that
again on every request: leaderboard, pool report, null comparison, window comparison and graduates. The Live page asks for four
of them at once, in one Python process, so they slow each other down. A leaderboard request had no answer after 100 seconds.

The browser opens about six connections to one server. When slow requests hold them all, even the code of the next page has to wait.
The smoke test showed this: the page opened after Live and Discoveries stayed empty for 15 seconds.

Once the pool is in memory, each summary takes under 0.2 seconds.

## Options considered

1. **Publish a small summary file with each hunt.** Fastest, but it adds a generated file that can disagree with the pool. A good next step if 45 seconds hurts.
2. **Read in several processes.** The records refuse to be copied between processes, because they are immutable by design.
3. **Skip the checks when reading.** Refused. They protect every number on the page.
4. **Keep the checked records in memory, by file.** Chosen.

## Decision

- `app/research/lab/pool_cache.py` keeps the records of one pool. A file is read again only when its time, size or identity changes. A lock lets
  one request read while the others wait for the same result.
- The five endpoints use it. Hunts, merges and reports keep reading the files directly.
- The cross-sectional endpoint checks its own 92 MB pool the same way, about half a minute each time. It shows only the newest hunt, so it
  keeps that small view until a file of the pool changes.
- Dashboard requests to the lab stop when the reader leaves the page.

## Consequences

- The first visit after a start still takes about 45 seconds. Later ones are immediate, and other pages open at once.
- The API process keeps about 1.2 GB in memory after that first visit. Before, each request took that much for itself.
- No number, order or rule on any page changes.
- **Added 2026-12-31:** Python's garbage collection now waits while a pool is read. With four loads running at once, the research pool
  took 49 seconds instead of 70, and the cross-sectional pool 18 instead of 29. Every check still runs. A full collection after each load found nothing
  to free, and peak memory was 1.05 against 1.23 GB, and 0.93 against 0.88 GB.
- To reverse, read `PartitionedExperimentStore(path).all()` in the endpoints again.
