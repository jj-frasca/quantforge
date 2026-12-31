# ADR-602: Every price fetch also covers the days already stored

- **Date:** 2026-12-31
- **Status:** Proposed
- **Related:** ADR-004 (adjustment), ADR-006 (ingestion), FINDING-061 (range check)

## Problem

Stored prices are adjusted for splits and dividends as of the day they were fetched. The store keeps one row for each symbol, day and source, without the fetch date. Fetching two ranges separately can therefore go wrong in two ways:

1. **A hole.** Someone loads January to March and later September to November. A backtest from January to November finds a first and a last bar in the right place, so the loader does not fetch again. The months between count as one day. A test through the API ran on 130 of 240 days and reported nothing.
2. **A false jump.** Someone loads 2020 to 2024, the company splits 4 for 1, and then someone loads 2025. The two halves join with a fall of 75 % that never happened.

## Decision

`DataIngestionPipeline.ingest` widens each fetch to include every day already stored for that symbol and source. A successful fetch then replaces the whole stored history at once. If the quality gate refuses it, nothing is stored, as before.

`bars_ingested` and the quality report describe the wider range, because that is what was fetched and stored.

## Alternatives

- **Store the fetch date and compare it when reading.** It would also detect old rows, but needs a migration and a rule for which dates may be mixed.
- **Look for holes when reading.** This misses the false jump, and a long trading halt looks like a hole.
- **Compare overlapping days.** Two ranges next to each other share none.

## Limits

- Rows stored before this change stay as they are until the next fetch for that symbol. A database with old rows needs one fetch for each symbol.
- If the vendor leaves out a day it returned before, the old row for that day stays, on its old basis.
- A split without any later fetch leaves the stored history old but consistent.
- A later fetch takes longer when much is stored. It is still one request to the vendor.
- The research sweeps fetch prices directly and are not affected.

## How to reverse

Remove `_cover_stored` and its call. No stored format changes.
