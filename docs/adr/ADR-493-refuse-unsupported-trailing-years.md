# ADR-493 — Refuse a trailing-year figure the latest report does not support

- **Status** Accepted
- **Date** 2026-12-24
- **Deciders** Claude session #446, on Dot's request after an audit of the published files

## Context

ADR-489 dossiers take a 12-month figure from SEC company facts: the last
full year, plus this year to date, minus the same part of last year. The
code failed silently in three ways.

- **Stale tag.** When a filer stops using a tag, the code returned the last
  annual value, or a sum ending in an earlier quarter.
- **Two bases.** After a division is sold, the quarters are restated but the
  full year often is not. The sum mixed the two.
- **Two comparatives.** If two prior-year periods both matched, the order of
  the rows in the file decided which one was used.

A replay of the 855 figures on file found 33 stale and 8 on mixed bases,
and one with no comparative. None had two comparatives. Two published
tables used a stale figure (G-III operating profit, Lear stock pay).

## Options considered

1. Ask the author for the expected period end. This is explicit, but a
   mistyped date would fail in the same silent way.
2. Drop figures equal to the last annual value. This also removes correct
   figures, for example where both nine-month periods are the same.
3. Read the period end from the newest quarterly or annual report, and
   require every part of the sum to agree with it. Chosen.

## Decision

`latest_period_end` returns the period that the newest 10-Q, 10-K, 20-F or
40-F covers. `trailing_year` refuses unless:

- the tag is reported to that date;
- the same filing gives exactly one matching prior-year period; and
- that prior-year figure is within 1 % of the full year of what was filed
  when the full year was, or the full year was restated too.

The 1 % allows rounding and small relabelling. Among published figures,
accepted changes are at most 0.72 % and refused ones at least 3.2 %.

`facts.json` records `period_end`. A refused figure is null, with the
reason in `trailing_year_refused`. Annual figures are kept. A reported zero
is a value, not a missing tag.

The 42 refused figures are now null in the published files. The old values
remain in git history. No scenario input or result changed.

## Consequences

Authors must work out refused figures from the filing. The check cannot see
a restatement under 1 %, a wrong tag, or a one-off receipt. Crocs keeps its
older file, because its figures were built by hand under other names.
To reverse, restore the previous function and the previous files.
