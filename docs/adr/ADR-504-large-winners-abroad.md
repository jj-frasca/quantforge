# ADR-504 — Test large-company winners outside the United States, once

- **Status** Accepted; frozen before any foreign return was computed
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-501, FINDING-422, FINDING-424

## Context

Five batches with 123 ideas gave no lead. One idea kept passing the first stage:
hold what rose most over the past year. It passed among US industries and among large US companies.
It then failed because so many settings were tried beside it.

A single test of one idea in unread data needs no such allowance. FINDING-422 said
that new evidence had to come from new months or another market. This is the second.

## Options considered

1. Open the US data after 1999 for the winners in ADR-501. That would go around
   the rule that stopped them.
2. Wait for new months. Useful, but it takes many years.
3. Test the same rule in Europe, Japan and Asia-Pacific. Chosen.

## The test

- **Data:** Ken French's 25 portfolios by size and past return for the three regions,
  November 1990 to October 2026, in dollars, 202610 vintage. Checksums are in
  `backend/scripts/winners_abroad.py`. I looked only at titles, spans and gaps. There
  are no gaps.
- **Rule:** exactly ADR-501's `winners_top`. Hold the fifth with the highest return
  over months 12 to 2, among the two largest of five size groups, by value.
- **Costs:** 34.5 % of the holding is replaced each month, less an allowance for its
  size, as in ADR-501. The price is 0.2 % per trade, twice the US figure.
- **Regions:** one third each, rebalanced monthly. This trade is not costed.
- **Comparators:** each region's whole market, and all its large companies by value.

The idea is **supported** only if both hold:

1. the larger of its two p-values, by ADR-499's test, is at or below 0.05;
2. its average gap to the regional markets has been positive since January 2012.

The second condition is there because this data was published up to 2011 in a
well-known study. Each region alone, and the gap to the US market, are reported and
decide nothing.

## What a result would mean

- **Support is not a lead.** The benchmark is each region's own market, not the S&P 500. Support
  would justify a new record that tests a real, investable US fund against the S&P 500.
- **Failure ends this idea** as a priority, unless new months change the picture.
- **I know parts of the answer.** Studies up to 2011 found this pattern in Europe and
  Asia-Pacific but not in Japan, and found it weaker among large companies. I do not know
  the figures for this exact rule or for the years since.
- If the true ratio is 0.5, the test passes about nine times in ten. At 0.3 it
  passes about half the time.

## Consequences

- One command, which refuses to run twice.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
