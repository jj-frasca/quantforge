# ADR-458: ADR-454 wrapper admission — SIC timing and the terminal formation

- **Status:** Accepted (data/wrapper policy only; no run). Supersedes ADR-454 implementation
  choice 17's "SIC filed on or before the formation date" and choice 13's "unknown SIC has no
  limit". ADR-454, -455, -456 and -457 are otherwise unchanged.
- **Date:** 2026-12-11 (UTC)
- **Deciders:** Autonomous session 387 under standing autonomy
- **Related:** ADR-454 §1 (five-session filing lag), §4 (window ends at the last complete
  formation year), "Input requirements"; ADR-455/456 (membership snapshot at the formation close);
  ADR-457 (pinned XNYS session labels through 2026-06-30); outcome-free ops reviews
  QF-ADR454-SIC-CUTOFF-01, QF-ADR454-SIC-METADATA-01 and QF-ADR454-TERMINAL-ROSTER-01
  (`~/claude-work/DOT_OPERATIONS_CURRENT.md`, 2026-12-10)

## Context

**SIC timing.** `fsds_filings.sic_as_of` gave each CIK the SIC on its latest FSDS submission
filed *on or before* the formation date, and broke same-date ties by input order. FSDS `filed` is
a date. SEC gives a filing accepted after 17:30 ET the next business day's filing date, so a row
filed on the formation date may have been accepted before or after the 16:00 close. The reviewer's
witness: one issuer with SIC 3571 at 15:30 and 6021 at 16:40 on 2025-06-30, both `filed
20250630`. The old rule picked 6021 in one row order and 3571 in the other, which moved the issuer
in or out of both the stock and the benchmark screens. The SEC FSDS `accepted` timestamp is only a
bound: acceptance at or after the close proves the row was not public before it, but SEC's
webmaster FAQ says acceptance does not establish when a filing became publicly available. No
source in hand gives an evidenced public-availability clock for FSDS rows. The verified fixtures
(SIC-METADATA-01) show what an intraday rule would also have to get right: EDT vs EST, and early
closes (13:00 on 2025-07-03 and 2025-11-28), which the ADR-457 label file does not carry.

**Terminal formation.** With the ADR-457 pin, the calendar yields 16 June formation labels,
2011-06-30 through 2026-06-30. The committed ADR-455/456 roster ends at 2025. The assembler
required a roster for every label; the evaluator required one only for labels before the last,
which it uses as the valuation endpoint and never rebalances at. The two disagreed on what the
endpoint demands.

## Decision

1. **SIC admissibility = the score's own lag.** A SIC record is admissible at formation F only if
   at least five pinned-calendar sessions fall strictly after its filing date and strictly before F.
   This is the same test ADR-454 §1 already pre-registered for the 10-K score (choice 6), applied to
   SIC; it is not a new publication lag. **No intraday clock is read**: not acceptance, not a header
   time, not a close time. A row filed on the formation day, or within five sessions of it, is
   inadmissible whether it was accepted before or after the close, in EDT or EST, on a full or
   early-close day. Five whole sessions also cover a filing accepted between 17:30 and 22:00 ET that
   carries the next business day's date.
2. **Choosing among admissible records.** Take the CIK's latest admissible filing date. Rows on that
   date that carry one distinct code collapse to it. Rows that carry two or more distinct codes are a
   **conflict**: the SIC is unknown for that formation. It is never resolved by file order, accession
   sort, or a fallback to an earlier date. Inadmissible rows never displace an admissible one.
3. **Accession integrity.** Each record carries its accession (`adsh`). The same accession appearing
   twice with a different CIK, filing date or SIC refuses the input (`ValueError`); identical
   repeats (for example the same accession in two quarterly files) collapse.
4. **Unknown SIC has reasons and a limit.** An unknown SIC is reported as `no_record`, `lag_only`
   (records exist, all inside the lag) or `conflict`. Unknown-SIC share now has its own ADR-455-style
   limit: strictly above 2 % of the original snapshot rows at any formation stops the run with
   `NOT_RUN_INPUT`. This prevents the stricter timing from silently enlarging the exclusion. (The
   2021 counts-only check found 1 unknown of 499.)
5. **What the SIC source is.** "The latest admissible SIC in the admitted FSDS submission subset."
   It is not a complete SIC change history (FSDS covers XBRL filings with rendered statements, not
   every EDGAR form), and it is not a claim about when a later-built quarterly ZIP was available
   (SEC reprocessed FSDS history in December 2024). The legal or effective SIC on a date is not
   claimed. If FSDS cannot supply enough admissible SIC, the run stays blocked; current issuer
   profiles are never used to fill gaps.
6. **The terminal formation.** The endpoint is the last formation label of the pinned calendar
   (2026-06-30 under ADR-457). It is a formation for admission purposes: its membership snapshot
   (ADR-455/456 cutoff), SIC and priced-member checks and limits apply exactly as at every other
   formation. A missing snapshot or a breached limit gives `NOT_RUN_INPUT`, and the evaluator now
   requires membership for every formation, including the last. It is not traded. No GP sort, no
   rebalance and no cost happen at it. Holdings are marked to its close, which needs their prices up
   to the endpoint and dated terminal events for any that depart earlier. No terminal turnover is
   invented, and the endpoint is never moved to 2025 because a 2026 input is missing.

## Alternatives considered

- **Use the acceptance timestamp against the official close.** Rejected. It needs a DST-correct
  clock, an early-close table, and per-row evidence, and even then acceptance before the close does
  not show the row was public. It can only refine exclusion. Rule 1 already excludes every same-day
  row with no clock at all.
- **Filed strictly before F (a one-day rule).** Rejected. It would be a new, undocumented lag, and a
  row filed the evening before could still be dated F−1 or F. Reusing the pre-registered five
  sessions adds no new parameter.
- **Fall back to the previous admissible date on conflict.** Rejected for now. It is a judgment
  call, and conflicts are expected to be rare. Unknown plus the 2 % limit is auditable and
  conservative.
- **Treat 2026-06-30 as an endpoint only and exempt it from roster evidence.** Rejected. ADR-454's
  input requirements list membership "for every formation". An exemption would be a quiet change.

## Consequences

- The 2026 membership snapshot (the last Wikipedia revision at or before the 2026-06-30 close, by
  the ADR-456 rule) is now a required input. It is not yet pinned.
- A few issuers whose only SIC evidence is within five sessions of a formation lose their SIC for
  that year. They are counted under `lag_only` and capped by rule 4.
- None of this reads a price, a fundamental or an outcome.

## How to reverse

Supersede with a new ADR before the ADR-454 run, for example one that adopts an evidenced
publication clock. After the run, this policy is frozen with it.
