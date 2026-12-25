# ADR-501 — Pre-register a batch of large-company ideas

- **Status** Accepted; frozen before any idea's return was computed
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-500, FINDING-422, FINDING-423

## Context

Neither of the first two batches found a lead. Neither asked which large companies to hold.
That is the most practical way to differ from the S&P 500, because large
companies are cheap to trade.

## Options considered

1. Test single companies. The names in the sealed studies may not be looked at,
   and free price histories leave out companies that failed.
2. Test published portfolios of all listed companies, one by one. Most of these
   effects are already well known.
3. Test the same portfolios, but put the weight on mixes, exclusions and
   switches. Chosen. An exclusion holds most of the market and trades little.

## Data

- Ken French's portfolios by size and one other property, 202610 vintage: past
  return over 12, 1 and 60 months, market beta, total risk and company-specific risk.
- Only the largest two of five size groups are used. Together they hold about
  750 companies today, and fewer in the 1960s.
- The text is cut before the book-value sections, so they are never read. The
  portfolios sorted on share issuance are left out, because they use company
  accounts and ADR-454 and ADR-480 are still pending.
- The S&P 500 total return index is fetched for stage 2 and not published.

Checksums are in `backend/scripts/style_batch.py`. Before freezing I looked only at
section titles, gaps, spans and one month of group sizes. There are no gaps.

## The batch

`IDEAS` in `backend/app/research/lab/style_batch.py` is the full list: 26 ideas
with 31 settings, each with its reason. Nothing may be added after this commit.

**Costs.** The published portfolios hide their own trading, so each group is
charged for it at 0.1 % of the amount traded. Monthly replacement is 34.5 % for past
return over 12 months, 90.9 % over 1 month and 24.6 % for company-specific risk. Those three
come from [Novy-Marx and Velikov](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf),
who measured tenths of the market. Three are my assumptions: 24.6 % for total
risk, 10 % for the 60-month return and 6 % for beta. A set that holds more of a
sort's companies is charged less. Moving between sets costs the same 0.1 %.
Small trades that restore equal parts of a mix are not charged.

## Stage 1: screen, July 1965 to December 1999

The method is ADR-499's. The two comparators are the market, and all large
companies held by value. Each setting takes the larger of its two p-values. At most
five families go through, at or below 0.01.

## Stage 2: confirm once, January 2000 to October 2026

The market is replaced by the S&P 500 total return. A survivor is a **lead** only
under ADR-499's four conditions: adjusted p-value at or below 0.05, a stage 1
deflated Sharpe above 0, overfitting probability below 0.5, and a long enough
record. If nobody passes stage 1, stage 2 is not run.

## What a result would mean

- **A lead is not a strategy.** It would earn a test on real funds, then paper
  trading. It admits nothing.
- **The bar is high.** With 34.5 years, stage 1 needs an active return of about
  0.45 times its own variation. A smaller true effect will usually fail.
- **I know parts of the answer.** The literature on past returns and low risk is
  well known to me, including how trend failed in 2009. FINDING-422 also showed
  me that industry trends stayed mildly positive after 1999. A pass by a simple
  trend rule is therefore weaker evidence than a pass by a new combination.

## Consequences

- The industry batch's screen and confirm steps are now shared. Its rules, limits
  and results do not change.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The findings stay.
