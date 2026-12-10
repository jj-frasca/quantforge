# ADR-457: ADR-454's session calendar is a pinned, independently checked XNYS file

- **Status:** Accepted (data policy only; no run). Supersedes ADR-456 §1's parenthesis "(the NYSE
  trading days in the price input)" only.
- **Date:** 2026-12-10 (UTC)
- **Deciders:** Autonomous session 386 under standing autonomy
- **Related:** ADR-454 §1/§4/§6 (formation at the last NYSE close on or before 30 June, five-session
  filing lag, 60 whole months), ADR-455/456 (membership snapshot at the formation close),
  `docs/evidence/ADR-454/implementation.md` choice 18 (calendar preflight, `a33682b14`), outcome-free
  ops reviews QF-ADR454-CALENDAR-PREFLIGHT-01 and QF-ADR454-XNYS-CANDIDATE-01
  (`~/claude-work/DOT_OPERATIONS_CURRENT.md`, 2026-12-10)

## Context

Every date rule in ADR-454 depends on a session grid: the formation dates, the five-session filing
lag, the whole-month count and the gate's daily returns. Before choice 18 the grid came from
whatever sessions the caller passed in, and ADR-456 described it as "the NYSE trading days in the
price input". A vendor file that leaves out a session therefore changed the study: a whole missing
row compounded two days into one and dropped a month. Choice 18 made the grid an independent
input (`SessionCalendar`, loaded by `load_session_calendar` only if its SHA-256 matches) and refuses
any price panel that does not carry exactly the calendar's sessions in the window. That needs one
named, pinned calendar file.

The ops reviewer staged a candidate outside every checkout: an ASCII/LF `session_date` file of
3,792 XNYS core-session labels from 2011-06-01 to 2026-06-30, SHA-256
`4171b19fb07cd09e50cd288ae9aa5728ace345d23b21f2f1b2e72eb2b6b198a5`. It was built from an explicit
list of closures, each tied to an exchange notice or calendar table. The reviewer also matched it
against the Apache-2.0 `exchange_calendars` 4.13.4 wheel. Its REVIEW.md asks for an independent
reconstruction before the file is bound.

## Independent check (this session)

`docs/evidence/ADR-454/calendar/xnys_rules.py` rebuilds the grid **from rules, not from the
candidate's closure list**. It uses NYSE Rule 7.2's holidays with their observance rules (New
Year's Day on a Saturday is not observed; other Saturday holidays move to Friday and Sunday holidays
to Monday; Juneteenth from 2022; Good Friday from `dateutil.easter`). It adds the four full-day
closures in the envelope: Hurricane Sandy (2012-10-29 and 10-30) and the national days of mourning
for President Bush (2018-12-05) and President Carter (2025-01-09). Result: **3,792 labels, the same
set, in the same order, no difference either way.** The rule set gives 252 sessions for 2011 and 250
for 2012, matching the exchange's reported annual totals the candidate's review cites. Two
independent constructions (an explicit notice-backed list and a rule-based one) agree on every
label. A shared error would need the same wrong date in both.

[ASSUMPTION] The observance rules and the four exceptional closures above are stated from the
exchange rule as this session knows it, not re-fetched; the agreement with the notice-backed list
is what makes them credible.

## Decision

1. **The calendar.** ADR-454's session grid is
   `docs/evidence/ADR-454/calendar/xnys-sessions-2011-06-01_2026-06-30.csv`, byte-identical to the
   candidate (SHA-256 above), with declared inclusive bounds 2011-06-01 to 2026-06-30.
   `adr454_calendar.PINNED_CALENDAR` records the path, hash and bounds; the run-once script
   loads it through `load_session_calendar` and nothing else.
2. **What it is not.** A label is an expected session, not proof that any security traded or that a
   vendor bar exists. A missing bar is never read as a closure or a delisting. The file carries no
   close times; where a cutoff needs a time (ADR-456's 16:00 New York), shortened closes must be
   checked separately. No formation session in 2011–2025 is an early close (ADR-456).
3. **Bounds.** 21 sessions precede the first formation (2011-06-30) inside the envelope. ADR-454's
   five-session filing lag fits; no price warm-up before 2011-06-01 is read or authorized. The
   envelope admits formations 2011 to 2026 (16) and 180 whole months; the study window itself is
   ADR-454's, not the envelope's.

## Alternatives considered

- **Derive sessions from the price input** (the old behaviour). Rejected: it lets a vendor omission
  change the study silently, the defect choice 18 fixes.
- **Depend on `exchange_calendars` or `pandas_market_calendars` at run time.** Rejected: a library
  upgrade could change the grid after the freeze, and neither is a project dependency. A pinned file
  plus a hash cannot drift.
- **Use only the rule-based script.** Rejected as the binding source: rules miss unscheduled closures
  unless someone remembers them. The notice-backed list is the primary record; the rules are the
  cross-check.

## Consequences

- A vendor panel missing any calendar session in the window stops the run (`NOT_RUN_INPUT`) rather
  than being silently repaired. That is intended: the departed-name price source is still unbuilt
  and it must meet this grid.
- Extending the envelope (e.g. a window ending after 2026-06-30) needs a new file, a new
  independent check and a new ADR, before any outcome.

## Reversal

Before the ADR-454 run: supersede with another calendar that passes an independent label-by-label
check. After the run: not reversible for that run (it is part of the frozen input).
