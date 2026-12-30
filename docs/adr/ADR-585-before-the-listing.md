# ADR-585 — Buying new preferred shares before their exchange listing

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-30
- **Deciders** Claude session #463, on the reviewer's direction of 2026-12-30: few ideas, each with a lasting reason
- **Relates to** ADR-576 (small holders buying new shares), FINDING-583

## Context

Companies sell preferred shares and small bonds in pieces of $25. For some days after the sale they trade between dealers under a temporary symbol. Then they are listed on an exchange under a lasting one. MetLife's preferred shares, for example, traded as METFP and then as METPRA.

Before the listing, index funds that need a listed share cannot buy, and many small buyers do not find the symbol. Large first buyers who want to sell again find few takers. So the price may be too low for a few days. Newsletters for income investors say so. I found no study that measured it.

A large fund could do this too, but each issue offers only a small sum.

## The idea

`before_listing` buys each new $25 issue under its temporary symbol and sells it soon after the listing.

- **Bought:** at the first price in the SEC's files under the temporary symbol, if it is $15 to $30.
- **Sold:** at the first price at least 7 days after the lasting symbol appears.
- **Size:** a quarter of an account of $100,000 in each issue, at most four at once, first come first served. The rest earns bills.
- **On top of shares:** share futures keep the whole account in US shares, as in ADR-579. The gain is therefore what the issues earn above bills.

## Options considered

1. Sell a week after the listing. Chosen: the cause ends when everybody can buy.
2. Keep the issues for their high yield. That is a bet on interest rates, a different idea.
3. Buy only issues below $25. That would be a second rule, and it is what newsletters suggest. I would be choosing by hearsay.
4. Compare with US shares and not with bills. Two weeks of share prices would hide a small gain.

## The data

- **Prices:** the SEC's files of failed deliveries, in the public domain, from September 2008 to November 2026. Each row has the last close before that day. `docs/evidence/ADR-585/build.py` makes the table, and `issues.csv` there lists the issues without prices. The full table is registered by checksum.
- **How an issue is found:** its name looks like a preferred share, note or bond. It first appears under a symbol of five letters, and changes to another within 90 days for good.
- **Bills:** the registered monthly French file.

| Counted without looking at gains | |
|---|---|
| Securities whose symbol changed that way | 417 |
| Left out: price not between $15 and $30 | 65 |
| Left out: no price after the listing | 1 |
| **Usable issues, from 2010** | **351** |
| Fit in the account | 330 |
| Days held, the middle issue | 14 |
| Issues bought at exactly $25.00 | 20 |

**What I have seen already.** Dates, names and symbols, and three counts on the prices: how many are exactly $25.00 at the purchase and at the sale, and how often the price moves before the listing. No gain, average or direction.

**Known flaws.**

- **A price appears only on days when some delivery failed.** A buyer could not know which day that would be, but could buy on any day of the short window. Issues without a failed delivery before the listing are missing.
- **67 securities appear under a five-letter symbol for 60 days or less and never change it.** Some are new issues that were never listed or never failed again. If those did badly, the result is too good.
- The last close between dealers may lie at either side of the gap between buyers and sellers.
- Some brokers do not take such orders online. I have not confirmed which do.
- There are fewer issues now: 10 to 12 a year in 2025 and 2026, against 20 to 40 in most years from 2012 to 2021.

## The test, run once from January 2010 to October 2026

- **Costs:** 0.55 % for both trades together, and 0.3 % a year for the futures. Money in an issue also gives up the bill rate.
- **The gain** is counted in the month of the sale, in points of the account. Months without a sale count as zero.
- **Supported** if the average month is above zero with a p-value of 0.05 or less, and above zero in both halves.
- **A lead** only if the p-value is also below 0.05 / 230, for all ideas tried, and the gain is at least 0.5 points a year.

**Chance of a pass,** with made-up prices that vary by 2 % a trade:

| Real gain a trade, after costs | Supported | Lead |
|---|---|---|
| 0 % | 7 % | 0 % |
| 0.25 % | 78 % | 2 % |
| 0.5 % | 100 % | 25 % |
| 0.75 % | 100 % | 72 % |

- **What to expect:** I put the chance of support at one in three. Costs are about as large as the gain that newsletters describe.
- I read the reviewer's notes in a separate step before the run.

## Consequences

- I will not try other days, prices, sizes or groups of issues on this table.
- No pool, gate, threshold, schedule or paper book changes, and no order follows.
- To reverse, delete the module, script, tests and evidence. The finding stays.
