# ADR-572 — Industries whose sold shares are nearly always delivered

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-535, FINDING-570

## Context

Someone who doubts a share can borrow it and sell it. When it is hard to borrow, fewer doubters can
act, and the price may stay too high. Sold shares are then also delivered late more often. The SEC
publishes every share that was not delivered on time.

Studies of single companies report lower returns after many failed deliveries (Autore, Boulton and
Braga-Alves 2015; Stratmann and Welborn 2016). For whole industries, Chung, Liu and Wang (2021) report lower
returns where more shares are sold short. Another study finds no such link worldwide. I have read
only summaries of these papers, and found none that uses failed deliveries for industries.

## The idea

`few_undelivered` holds ten of 49 industries in equal parts, in place of US shares. It chooses again
each month.

- **The figure** is a company's undelivered shares as a part of all its shares, averaged over the
  days of the first half of the month. It counts at most 0.5 %, the level at which the SEC's rules call a share a problem.
- **The score** is the plain average over an industry's companies, over 12 months. The ten lowest are held.
- An industry with fewer than five companies in the last month used is left out.
- **Trades** wait one more month. The SEC posts the first half of a month at that month's end.

## Options considered

1. Failed deliveries. Chosen: free, public, daily, and with companies that later disappeared.
2. Shares sold short. This is the usual figure, but I know of no free history for listed companies over these years.
3. The same figure for single companies. Sorting many small shares costs more to trade, and the project has no
   free returns for companies that disappeared.

## The data

- **Failed deliveries:** the SEC's files, July 2011 to November 2026. I read the number of shares and ignored the prices.
- **Who belongs where:** each company's ticker and industry code from its own latest report at that time, out of the SEC's quarterly data sets. So companies that later disappeared are
  included. Between about 3,500 and 5,800 companies a month, except for 1,468 in the first.
- **All shares:** the count each company reports, at least four months old.
- **Industries, US shares and bills:** Kenneth French's files, by their registered checksums.
- The two tables and the script that made them are in `docs/evidence/ADR-572/`.

**What I have seen already.** Returns of these industries under many other ideas in the ledger, which cover these years
too. I also know that drug companies, often sold short, had poor years after 2021. No result of this idea.

**Known flaws.**

- **Small companies decide the figure,** because each counts the same. Large ones decide the industry's return.
- Shares fail for other reasons too, such as clerical errors and market making.
- Some industries have few companies: textiles has about six, and is held three months in four.
- The share count is not adjusted when a company splits its shares, until its next report.
- The order looks much like one from dull to exciting industries. A gain could come from that, and calm industries were tested before.

## The test, run once from August 2012 to October 2026

- Costs: 0.1 % of each trade.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger
  p-value at or below 0.05, and a gain in both halves.
- **It must also beat all industries held equally.**
- **What to expect:** fourteen years is short, and large technology companies led the market. I put the chance of a pass at about one in thirty.
- A supported idea is not a lead. It would need a test against the S&P 500 that counts every idea tried, then 218.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 171 months with at least 46 industries to choose from, and none without a return. About 0.9 of
the ten are replaced each month. Ships, boxes, paper, textiles and banks are held most often. It printed no return. The whole run was also rehearsed on random returns.

## Consequences

- I will not try other windows, limits, averages or numbers of industries on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and tables. The finding stays.
