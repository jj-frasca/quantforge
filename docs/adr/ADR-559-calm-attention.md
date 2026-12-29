# ADR-559 — Shares after weeks in which fewer people read about economics

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-558

## Context

Moat, Curme and others (2013) counted views of Wikipedia pages on finance and economics. Between December 2007 and April 2012, views had risen before the US market fell. Their argument is that people gather information when they worry, and sell some time later. No idea in the ledger uses what people read.

The counts are public, free of copyright, and exact. Those of the current kind start in July 2015, three years after the paper's data end.

## The idea

`calm_attention` holds US shares worth 150 % of the money after a week in which views fell, and 50 % after a week in which they rose.

- **Pages:** those linked in the section "General economic concepts" of Wikipedia's page "Outline of economics", in its version of 12 June 2015. That version was written before the first tested month.
- **A rise:** each page's views from Monday to Sunday, against the average of its own three weeks before. The middle page decides, so one page in the news cannot.
- **Trades:** at the close of the first trading day after the week ends.

I could not open the paper, because its publisher and the public archive refused automatic readers. The three weeks and the use of this section are from my memory of it. The middle page is my own choice.

## Options considered

1. A fixed list of pages, chosen in 2015. Chosen: nobody could pick pages that later turned out well.
2. A few pages such as "Recession" or "Stock market crash". Picking them today would use hindsight.
3. Pages of the 30 Dow Jones companies. The list changes, and views of a company follow its products.
4. Search counts from Google. Their terms do not clearly allow this use, and old figures change from one download to the next.

## The data

- **Views:** daily counts by people, not robots, from the Wikimedia Foundation, summed by week from 6 July 2015 to 1 November 2026. They are free of copyright (CC0). Kept in `docs/evidence/ADR-559/views.csv.gz`.
- **Pages kept:** 185 of 287. The others had fewer than 70 views in at least one week, mostly because the page was renamed or merged.
- **Shares and bills:** Kenneth French's daily file, by its registered checksum.

**What I have seen already.** The paper's summary, and the general history of US shares since 2015. No result of the idea.

**Known flaws.**

- **Students read these pages.** Views fall in holidays and rise when terms start. So the idea holds more shares in summer and at the end of December, whatever people worry about.
- The rule for keeping pages looks at all years. It does not look at returns.
- Eleven years are few. They hold one crash and one long fall.
- The number of robots counted as people may have changed over the years. Only the change against three weeks before matters here.

## The test, run once from September 2015 to October 2026

- Every month is after the paper's data.
- Costs: 0.02 % of each trade, and bills plus 0.5 % a year on borrowed money.
- Daily gains are added up by month. The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves. There is one idea, so nothing is adjusted.
- **What to expect:** I put the chance of a pass at about one in twenty.
- A supported idea is not a lead. It would need a second test in another language and country, and a test against the S&P 500 that counts every idea tried, now 203.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted 185 pages and 588 weeks, with a rise in 46 % of them, and 2,808 trading days. It printed no return.

## Consequences

- I will not try other pages, windows or sizes on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and views. The finding stays.
