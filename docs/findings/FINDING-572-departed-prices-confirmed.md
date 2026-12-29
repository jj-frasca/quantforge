# FINDING-572: Prices of departed S&P 500 members hold up against a second source

- **Date:** 2026-12-29 (session #460)
- **Number:** published as FINDING-570 in `f2cfd72c1`, and renumbered because another finding took 570 too
- **Concerns:** ADR-474 (month-end prices), ADR-478 (what holders received), ADR-479 (returns), ADR-480 (proposed study)
- **Scope:** prices only. I computed no portfolio, score or ranking. ADR-454 and ADR-480 remain unrun.

## Why it matters

A fair test on S&P 500 members needs prices for the companies that were later bought or failed. No free
vendor has them, so ADR-474 took them from fund filings. For members that still trade, those prices
matched Yahoo. For departed members there was nothing to compare them with.

## The second source

The SEC publishes a file of trades that were not delivered on time. Each row gives the share's
closing price of the day before, also for companies that no longer exist. So the first
settlement date of a month shows the close that ended the month before. A share appears only if some
trades failed, so part of the months cannot be checked.

I fixed the matching before looking at any difference: the ticker from that year's index list, and an issuer name that shares a word with the
company's known names.

## Result: month-end prices

| | Departed members | Current members |
|---|---|---|
| Prices in the table before June 2026 | 21,660 | 67,696 |
| Compared | 13,010 (300 companies' shares) | 34,662 |
| Equal, within rounding and one cent | 12,993 | 34,642 |
| Different | 17 | 20 |

None of the 37 differences shows a wrong price in our table:

- **29 are another company's share under the same ticker,** or another class of the same company. New
  News Corp took NWSA from 21st Century Fox in 2013, for example.
- **4 are splits** that the SEC's file showed a few days late: Apple, Whole Foods, Bio-Techne and Old Dominion.
- **3 look like the last price under an old ticker:** Sara Lee, SAIC and Coach changed theirs at that time.
- **1 is a deal price.** Funds held Citrix at the $104.00 it was bought for, and it last traded at $103.90.

## Result: what holders received

For 95 of the 131 endings, both the last close and the price of everything received were in the files.
I narrowed the days used here after a first look, because the files repeat a last price after a share has stopped trading.

| | Compared | Median gap | Within 1 % | Within 3 % |
|---|---|---|---|---|
| Paid in cash | 45 | 0.08 % | 40 | 43 |
| Paid partly or wholly in shares | 50 | 0.17 % | 40 | 44 |

Of the eight gaps above 3 %:

- **Three come from my comparison, not from the table.** The buyer's price was from before a reverse split (Progress Energy), a share
  consolidation (Johnson Controls) or a spin-off (Raytheon).
- **Three look like doubt about the deal just before it closed:** Hess, Medco and Pepco. I did not check the news of those days.
- **Walgreens** also gave a right to later payments, which the table counts as zero and marks as such.
- **Ansys** had a reported close about 5 % below the implied deal value. The gap remains unresolved.

### Ansys follow-up, December 29, 2026

The comparison used settlement date `20250717` for both Ansys and Synopsys.
The [SEC's field definition](https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data)
puts both closes on the previous day, July 16. [Nasdaq's merger notice](https://m.nasdaqtrader.com/TraderNews.aspx?id=ECA2025-373)
identifies that as the last trading day. Trading halted after the extended
session and the merger closed before the next open.

[Synopsys announced all necessary approvals on July 14](https://news.synopsys.com/2025-07-14-Synopsys-Receives-All-Necessary-Approvals-for-Proposed-Acquisition-of-Ansys).
That announcement preceded the final trading day. The [closing filing](https://www.sec.gov/Archives/edgar/data/1013462/000114036125026141/ef20052066_8k.htm)
and Nasdaq agree on $199.91 plus 0.3399 Synopsys shares per ordinary
eligible share. The comparison values the stock leg at the same nominal
close as the target. ADR-478 separately uses the first admitted mark on
or after the effective date.

This check of one previously flagged gap found neither a late approval
announcement nor a difference in the intended quote dates. The SEC
cautions that its closes can differ from other sources. Resolving the
gap requires independently verified July 16 closes for both securities.
No price was replaced and no return was recomputed.

## One error found and fixed

Old Chubb had a price for January 2016, although ACE had bought it on the 15th. ACE took the name Chubb, and the table
gave old Chubb the price of ACE's share. Old Chubb's returns for that month were −14.8 % and then +15.8 %.
The right figure is one return of −1.2 %. Together the two wrong ones came to nearly the same, but a study that counted them
apart would have been misled. ACE also gains the January price it was missing.

The month-end comparison could not see this, because the SEC's file also has ACE's share under that
ticker. It showed up when I compared old Chubb's last price with what its holders received. A new test now refuses any price
dated after a company ended, and no other class broke that rule. ADR-474 has the details.

## What this does not show

- 8,534 prices of departed members had no row to compare, and 116 had only another issuer's. They rest on ADR-474's own rules.
- The SEC does not guarantee the prices in its files.
- Dividends, splits and spin-offs were not checked here.
- The 36 endings without a comparison include the four that ADR-478 left unpriced. Its nine pending
  classes are outside the 131.
- ADR-480 still needs its outside review. This removes one doubt about its inputs and settles nothing else.

## Files

`docs/evidence/FINDING-572/`: `check_fails.py`, its `output.txt`, `marks-that-differ.csv` and `endings.csv`.
