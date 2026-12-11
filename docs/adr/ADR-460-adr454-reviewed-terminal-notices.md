# ADR-460: ADR-454 terminal events need a reviewed, same-class Form 25 classification

- **Status:** Accepted (data/wrapper policy only; no run). Supersedes ADR-454 implementation
  choice 15's "a Form 25 or 25-NSE in the window makes a terminal event". ADR-454 through
  ADR-459 are otherwise unchanged.
- **Date:** 2026-12-11 (UTC)
- **Deciders:** Autonomous session 389 under standing autonomy
- **Related:** ADR-454 delisting rule (last-close fallback, flagged); implementation choices 14,
  15 and 17; outcome-free ops review QF-ADR454-TRANSFER-CONTINUITY-01
  (`~/claude-work/DOT_OPERATIONS_CURRENT.md`, 2026-12-11)

## Context

`edgar_delisting.terminal_event_from_notices` turned a security's missing close into a terminal
event (sold at the last close, value reinvested pro rata, charged as a forced sale) whenever the
issuer's CIK had any Form 25 or 25-NSE filed from 30 days before to 7 days after the last price
date. A Form 25 removes a class from one exchange. It does not say the class stopped trading.
The reviewer gave two verified venue transfers in the ADR-454 universe:

- Viacom (CIK 0001339947): a Form 25 filed 2011-11-30 removed both share classes from NYSE;
  class B moved to Nasdaq (VIA.B → VIAB) and traded from 2011-12-01.
- Cboe (CIK 0001374310): a Form 25 filed 2018-09-14 withdrew the Nasdaq listing; the common
  moved to Cboe BZX with the ticker unchanged.

If a vendor series for either class stops at the old venue, the old matcher sells a security
that kept trading, which invents turnover and a cash-like gap in both legs. The matcher was also
CIK-only, so a notice for a sibling class (Viacom class A) would end class B. The reviewer
reproduced both failures on synthetic series through the published code.

The submissions JSON carries the form type, filing date and accession, but not the class, the
venue or whether a successor listing exists. Those facts are only in the filing documents and the
issuer's announcements, so a machine rule on the metadata cannot separate the cases.

## Decision

1. **A matched notice is evidence that must be classified, not a terminal event.** For every
   in-window notice (same window as choice 15) of a security whose series ends before the panel
   end, the input must contain a reviewed classification keyed by (accession, security id
   `<CIK>:<snapshot ticker>`). The classification states one of:
   - `terminal`: this class stopped trading. It carries the class's last trading day, from
     evidence independent of the price file.
   - `transfer`: this class moved venue or symbol and kept trading. It carries the old and
     successor listing and the first successor session.
   - `other_class`: the notice concerns a different class of the same issuer.
   Each classification lists at least one evidence reference (the Form 25 and the issuer
   document that settles the class and venue).
2. **Terminal event only from a `terminal` classification whose last trading day equals the
   series' last valid close.** If the dates differ, the input refuses (`NOT_RUN_INPUT`): the
   vendor's series ends early or late against the evidence.
3. **An unreviewed in-window notice refuses** (`NOT_RUN_INPUT`). It is never read as a
   delisting by default.
4. **`transfer` and `other_class` create no terminal event.** The series must then continue
   under the same `<CIK>:<ticker>` key on every pinned session (choice 17 already requires the
   price input to follow renames). A missing successor bar stays an unexplained missing close,
   which the account refuses and the evaluator maps to `NOT_RUN_INPUT`. No sale, no synthetic
   price, no dropped row.
5. **Conflicting classifications refuse.** A security with both a `terminal` and a `transfer`
   classification in the same window refuses.

The classification table is a future committed input, built from filing documents before any
price is read. It is not built here; ADR-454 stays blocked on a departed-name price source.

## Alternatives considered

- **Keep the CIK-wide filing-date rule.** Rejected: it sells transferred classes, as the reviewer
  showed on two real cases.
- **Infer a transfer when the vendor has bars after the notice.** Rejected: it lets the price file
  decide what the event was, which choice 14 forbids, and it cannot tell a transfer from a
  sibling class or a ticker reused by another issuer.
- **Match on the effective date (filing + 10 days).** Rejected: for 25-NSE notices after a merger
  the class stopped trading before the filing, so the effective date does not fix the last
  trading day.
- **Allow a tolerance between the reviewed last trading day and the last close.** Rejected:
  any tolerance admits a truncated vendor series as a delisting, which is the failure being fixed.

## Consequences

- Every departed member with an in-window notice needs a reviewed row before the run (about 199
  issuers had at least one notice in the #383 metadata pass). That is document work, not price
  work, and can be done blind to outcomes.
- The run is stricter: a vendor series that ends a day early against the evidence now stops the
  run instead of being accepted.
- `build_adr454_inputs` takes a required `notice_reviews` argument.

## How to reverse

Supersede before the ADR-454 run with another rule that binds the class and the end of trading
from evidence independent of the price file. Reverting to the CIK-wide filing-date rule needs an
argument for why venue transfers cannot occur in the window.
