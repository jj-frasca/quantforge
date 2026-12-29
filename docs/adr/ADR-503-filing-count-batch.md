# ADR-503 — Pre-register a batch of industry ideas from SEC filings

- **Status** Accepted; frozen before any idea's return was computed
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-502, FINDING-422, FINDING-425

## Context

Four batches of ideas gave no lead. All of them used only past returns, company
size and the calendar, which many others have searched. SEC filing dates are free, exact and
never revised. They show which industries are raising money, being bought, or
reporting late. This project has never compared them with returns.

## Options considered

1. Use filings to pick single companies. Prices of the sealed names may not be
   looked at, and free price histories leave out failed companies.
2. Use total filing counts to time the whole market. There are too few
   independent periods since 1996.
3. Count filings by industry and rank the 49 industries each month. Chosen.

## Data

- The SEC's quarterly form indexes, 1994 to September 2026. No line of a counted
  form was unreadable.
- Each company's industry code from the SEC's submissions archive of 2026-12-25,
  grouped by Ken French's definitions of 49 industries. Asset-backed trusts and
  blank-cheque shells are left out.
- The resulting counts are in `docs/evidence/ADR-503/filing-counts.csv.gz`, which
  `backend/scripts/filing_counts.py` builds. SEC data may be republished.
- ADR-499's industry returns, and the S&P 500 total return, which is not saved.

A filing dated on or after a month's last weekday counts from the next month.
Institutional ownership forms are not used. No amounts from company accounts are read.

**One known flaw:** the industry code is today's, not the code at the time. A
company that changed its business is counted in its new industry throughout.

## The batch

`scores` in `backend/app/research/lab/filing_batch.py` is the full list: 20 ideas with
28 settings. `REASONS` says why each might work. Nothing may be added after this
commit. The rule is ADR-499's: hold the top 10 of 49 industries in equal parts, and pay 0.1 %
per trade. Ties go to the earlier industry in the file's order. Before freezing I looked
only at the counts and at how many industries each idea can rank.

## One look at the whole span: July 1998 to October 2026

Electronic filing became compulsory in May 1996, and comparisons with the year
before need two years. Splitting 28 years into two stages would leave each too
short, so there is one test and no second stage.

Each setting must beat the S&P 500 and an equal holding of all industries, and takes the
larger p-value. A setting is a **lead** only if:

1. its p-value is at or below 0.05 after Holm's adjustment for all 28 settings;
2. it is the best of its idea and among the five smallest p-values;
3. its deflated Sharpe is above 0, the batch's overfitting probability is below 0.5
   and the record is long enough, as in ADR-499;
4. it beat the S&P 500 in both halves, to August 2012 and after.

## What a result would mean

- **A lead is not a strategy.** It has no untouched data left to confirm it, so it
  would need new months or another country. It admits nothing.
- **A failure is weak evidence.** The best setting needs a yearly gap of about 0.62
  times its own variation. If the true figure is 0.5, it passes about one time in four.
- I know the published work on share sales and later returns, mostly for single
  companies. From FINDING-422 I also know how equally held industries did after 1999.

## Consequences

- One command, which refuses to run twice.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, scripts, tests and counts. The findings stay.
