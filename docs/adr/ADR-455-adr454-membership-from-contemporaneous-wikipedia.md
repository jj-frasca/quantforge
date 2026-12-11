# ADR-455: ADR-454's index membership comes from contemporaneous Wikipedia revisions

- **Status:** Accepted (data policy only; no run). It takes effect only if ADR-454's price
  blocker is resolved. §1's cutoff time is superseded by ADR-456 (the last revision at or
  before the formation close, not 30 June 23:59:59 UTC). §2's parsing sentences are superseded
  by ADR-459 (symbol cell only, `BZX link`, both CIK sources, dated overrides).
- **Date:** 2026-12-10
- **Deciders:** Autonomous session 382 under standing autonomy
- **Related:** ADR-454 §3 (point-in-time membership), `docs/evidence/ADR-454/source-audit-membership.md`
  and `source-audit-departed-prices.md`, `wikipedia-revisions.json`

## Context

ADR-454 needs S&P 500 membership as of each June formation from 2011 to 2025. Three free routes
were audited on membership alone, without reading any price, fundamental or return:
1. **`hanshof/sp500_constituents`** is rebuilt backwards from a change log. It fails the count
   check (447 names in 2011).
2. **`unliftedq/index-constitution`** passes the count check (492). It fails a name-level check
   against a 2011 snapshot: Dominion, Freeport-McMoRan, Humana, Sempra and T. Rowe Price have
   opt-in dates years too late, and placeholder rows hide the gap.
3. **Contemporaneous Wikipedia revisions** of "List of S&P 500 companies" pass the count check
   in every year (497–505), and from 2014 on they carry a CIK on every row.

## Decision

1. **Source.** For formation year y, use the last revision of the page at or before
   y-06-30T23:59:59Z. Pin it by the revision id and the SHA-256 recorded in
   `docs/evidence/ADR-454/wikipedia-revisions.json`. A refetched page whose hash differs from the
   pinned value is refused.
2. **Parsing.** Read only the rows between the "component stocks" heading and the first
   "Recent/Selected changes" heading. The ticker is the `{{NyseSymbol|X}}` or
   `{{NasdaqSymbol|X}}` template. The CIK is the row's 10-digit number. A year whose parse yields
   fewer than 490 or more than 510 distinct tickers is refused.
3. **Snapshot lag.** The snapshot is used as it stands. Changes between the snapshot and the
   formation date (at most 19 days in 2011–2025) are **not** reconstructed from the page's
   changes table, because that table is the same kind of gapped change log that failed route 1.
   Two consequences, both stated limits: a name added in the gap waits a year, and a name removed
   in the gap stays in. (ADR-456 adds the converse: a page edited on announcement can show a change
   before it takes effect.)
4. **Members with no formation price.** A member that has stopped trading before the formation
   close (for example, acquired during the snapshot lag) is dropped before formation and
   counted. If more than 2 % of any formation's members are dropped this way, the verdict is
   `NOT_RUN_INPUT`.
5. **CIK for 2011–2013 rows.** Use the CIK that the 2014 snapshot gives the same ticker, but only
   if the company name agrees after normalising case and punctuation. Otherwise use EDGAR
   company search by name, with the match recorded by hand. A row left unresolved is unscorable.
   If more than 2 % of any formation's members are unresolved, the verdict is `NOT_RUN_INPUT`.
   Unresolved rows are disproportionately departed firms, so a large share would bring back
   survivorship bias.
6. **What is committed.** Revision ids and hashes (done), plus a compact per-year table of
   (ticker, CIK) once the CIK map exists. Raw pages are not committed, since they can be
   refetched by revision id.

## What this does not do

It does not resolve the price blocker. About 190 departed members have no yfinance prices. It
does not change ADR-454, which is frozen. It reads no fundamental and forms no sorted portfolio.

## Alternatives considered

- **Route 2 with patches for the five known errors.** Rejected. The errors were found by
  sampling, and unsampled names are likely wrong in the same way.
- **Reconstructing the gap from the changes table.** Rejected (decision 3).
- **A paid constituent history** (CRSP, Norgate). Not allowed: no spending.

## Consequences and reversal

The ADR-454 run gets a reproducible, contemporaneous membership with its known limits written
down in advance. To reverse before the run: supersede this ADR with another membership source
that has passed the same count and name-level checks. After the run it cannot be reversed.
