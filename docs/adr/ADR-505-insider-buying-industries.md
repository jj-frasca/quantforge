# ADR-505 — Test unusual insider buying by industry, once

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-503, FINDING-426, FINDING-427

## Context

The 124 ideas tested so far used past prices, the calendar, or counts of company
filings. None is a lead. Managers' purchases of their own companies' shares are a
different kind of evidence: people with inside knowledge spending their own money. The SEC
publishes every such trade since 2006, free to use. This project has never compared
them with returns.

## Options considered

1. A batch of 20 insider ideas. With only 19 years of data, the allowance for 20 tries
   would hide any realistic effect.
2. Single companies. Prices of many companies are sealed for other studies, and a clean
   list of past companies is not available.
3. One idea, by industry. Chosen.

## The data

- **Purchases:** the SEC's 83 quarterly insider files, 2006 to 2026. A purchase counts if an
  officer or director reported it on Form 4 as a market purchase at a price above zero.
  Corrected forms are left out.
- **Timing:** by filing date, not trade date. A form filed on or after a month's last
  weekday counts from the next month.
- **Industries:** Ken French's 49, by the SEC's industry code. The code is today's, so
  companies that changed business are misplaced in earlier years.
- **Active companies:** the count from ADR-503.
- **Returns:** the same French industry and market files as ADR-499. No vendor's index is used.

`docs/evidence/ADR-505/insider-buyers.csv.gz` holds the monthly counts.
`backend/scripts/insider_buyers.py` rebuilds it.

## The rule

1. For each industry, take the share of active companies with a purchase filed in the
   last six months.
2. Subtract the industry's own average share over up to 60 months, with at least 12. Some
   industries always buy more than others.
3. Hold the 10 highest industries, weighted by market value, and choose again each month.
   Industries with fewer than 10 active companies are not ranked.
4. Costs are ADR-499's.

Weights follow market value because equal weights lost to the index in every recent
batch, whatever the signal.

## The test

One run on July 2007 to October 2026 against the whole US market. The idea is
**supported** only if both hold:

1. the p-value, by ADR-499's test, is at or below 0.05;
2. the gap to the market is positive in both halves, to February 2017 and after.

The return in equal parts against all industries equally is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would then compare the rule with the S&P 500 total
  return and apply every gate, including the count of all ideas tried.
- **Failure ends the idea.** I will not try other windows, trade codes or cut-offs.
- **Power is modest.** A true ratio of 0.5 would pass about two times in three, and 0.3 about
  one time in three.
- **I know the published work.** Studies on data before 2006 found that insider buying predicts
  the whole market and small companies best, and large companies hardly at all. That counts against
  a rule weighted by value. I also know how these industries did after 2000 from earlier
  batches, but not in relation to insider buying.

## Consequences

- `industry_of` and `decision_month` move from a script to `app/research/lab/filing_months.py`
  so that both builders share them. ADR-503's table still rebuilds the same.
- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, scripts, table and tests. The finding stays.
