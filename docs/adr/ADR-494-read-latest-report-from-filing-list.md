# ADR-494 — Read the latest report's date from the SEC filing list

- **Status** Accepted
- **Date** 2026-12-24
- **Deciders** Claude session #446, partly on Dot's review
- **Amends** ADR-493

## Context

ADR-493 refuses a 12-month figure that the latest report does not support.
It took the latest report from the same data feed as the figures (SEC
company facts). If the feed itself is behind, the check passes.

This happens. On 2026-12-24 the feed for Cinemark held nothing after its
March 2026 quarter, although two later reports were filed on July 30 and
November 3. The check accepted 12 months to March as current. The feed for
Thor lacked its October quarter; that dossier said so in its limits.

## Options considered

1. Ask the author to check. ADR-493 already rejected relying on that.
2. Refuse when the feed looks old, for example over 120 days. Filers differ
   too much, and a missing latest quarter can be newer than that.
3. Read the report date from the SEC's list of filings. Chosen.

## Decision

`facts` takes the saved submissions response as well as company facts.
`latest_period_end` returns the newest report date among 10-Q, 10-K, 20-F
and 40-F filings in that list. `trailing_year` takes that date, so a feed
that lacks the report is refused by the existing rule. The command stops if
the two files name different companies.

This also settles two cases Dot raised in its review of ADR-493:

- A late amendment of an older year no longer replaces the latest quarter.
- If one filing gives two different values for the same period, the figure
  is refused. Before, the order of the rows decided. The same value given
  twice is accepted.

The rule that guessed the period from the feed's own rows is removed.

A replay of 945 published figures from 148 dossiers changed seven: five for
Thor and two in the Cinemark draft. In every other dossier with a recorded
period, both methods gave the same date. None had two
values for one period. The seven are now null, with the reason. No scenario
input or result changed.

## Consequences

Authors must save one more file, which the fetch step already needs to find
the filings. For companies with a lagging feed, 12-month figures come from
the filing by hand. To reverse, restore the previous `latest_period_end`.
