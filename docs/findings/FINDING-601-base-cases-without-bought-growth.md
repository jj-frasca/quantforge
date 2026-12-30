# FINDING-601: without bought growth, my base cases are too hopeful

- **Date** 2026-12-30
- **Session** Claude #464
- **Data** SEC filings and the prices already on the pages; no return was looked up
- **Corrects** [FINDING-414](FINDING-414-dossier-case-base-rates.md)

**Answer: about one in three comparable companies did as well as a typical base case, not 45 %.** FINDING-414 compared each page with
what similar companies earned three years later. Those earnings included ones that companies had bought with their cash. The pages count
that same cash as money for shareholders, so the history was too kind to them.

## What was compared

I used FINDING-414's own 14,510 three-year stretches and its method, on the 402 pages that fit it today. "Owner earnings" is the cash a
company makes after its spending on equipment and shares for staff. I removed the bought growth in three ways:

| History | Middle owner earnings after three years, today = 1 | Did as well as the bear case | As the base case | As the bull case | Enough to beat the index at the page's price |
|---|---|---|---|---|---|
| As in FINDING-414 | 1.07 | 70 % | 42 % | 26 % | 43 % |
| Spent at most 2 % of sales on companies, start year to third year after | 0.88 | 60 % | 32 % | 21 % | 33 % |
| Spent at most 2 % in the three years up to the start (starts from 2012 only) | 0.96 | 65 % | 37 % | 25 % | 37 % |
| **All companies, less 8 % a year on what they spent** | **0.88** | **62 %** | **31 %** | **18 %** | **32 %** |

- **The last row is the fairest.** It keeps every company and picks none by what happened later. At 5 % a year in place of 8 %, 34 % did as
  well as the base case.
- **FINDING-414 set 40 % to 60 % as the range that shows no lean.** All three corrected figures are below it, so the base cases lean hopeful.
- **The bear case is not rare.** 38 % did worse than it by the last row, not one in four. For the stress case it is 42 %, not one in three.
- **Most pages now miss the 35 % mark** that calls for extra evidence: 266 of 402 by the last row, against 100 before.
- FINDING-414 found 45 % on 72 pages. The first row is 42 % because there are 402 pages now.

[FINDING-599](FINDING-599-growth-without-buying-companies.md) found my sales growth about right. The gap is therefore mostly in margins, which
[FINDING-416](FINDING-416-margins-return-to-average.md) already showed to lean high.

## The four companies left

Share of similar companies that grew enough to beat the index at the page's price:

| Company | As in FINDING-414 | Less 8 % a year on purchases |
|---|---|---|
| Progress Software | 64 % | 54 % |
| Grand Canyon | 57 % | 46 % |
| First American | 57 % | 46 % |
| H&R Block | 55 % | 43 % |

Only 18 of 402 pages are above 50 %, against 107 before. Progress itself buys companies, so the last column does not remove its own need to spend.

## Limits

- **A quarter of the stretches have no end figure,** because the company was sold, failed or changed its reports. Among companies that spent
  little it is 30 %. A company sold at a good price is missing too, so the true share could be higher or lower.
  [FINDING-603](FINDING-603-what-became-of-the-missing-companies.md) looked at what became of them. The true share could be anywhere from 24 % to 47 %, so "no lean" is unlikely but not ruled out.
- **The 8 % is a choice.** It is close to the index return the pages use. Money spent late in the stretch is charged a full year's cost
  but may not yet have earned a full year.
- Companies that filed no figure for purchases count as spending nothing. Among low spenders that did file one, 31 % did as well as the
  base case, so this does not explain the result.
- Purchases paid for with shares are missed. That makes the corrected history too kind.
- I saw the first two rows' group sizes in FINDING-599, and kept its 2 % limit. The third and fourth rows were added after I saw the second,
  to check it. All of them are shown.
- The pages hold the exit multiple still and say nothing about a company's own prospects.

**What changes:** the index of company pages now gives these figures, and new pages must use the last row for the 35 % check. No published
page, view or shortlist rule changes.

**To repeat it:** `docs/evidence/FINDING-601/cases_without_deals.py`; the figures are in `result.json`. Separate code gave the same shares for
the bear, base and bull cases in all four rows.
