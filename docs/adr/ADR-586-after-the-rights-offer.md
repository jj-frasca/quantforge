# ADR-586 — Buying closed-end funds after their rights offers

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-30
- **Deciders** Claude session #463, on the reviewer's direction of 2026-12-30: few ideas, each with a lasting reason
- **Relates to** ADR-568 (activists in closed-end funds), ADR-585

## Context

A closed-end fund has a fixed number of shares. They trade on an exchange, often below the value of the fund's assets. That gap is the discount.

In a rights offer the fund lets its holders buy new shares below the market price. Some holders sell old shares to pay for the cheap new ones. Khorana, Wahal and Zenner ([2002](https://ideas.repec.org/a/cup/jfinqa/v37y2002i02p177-200_00.html)) studied 120 offers from 1988 to 1998. Funds were usually above the value of their assets when they announced, and below it by the end of the offer.

The selling should end once the new shares are delivered. If it had pushed the price too low, the price should come back. I found no study that measured this.

Many of these funds are small, so large investors cannot do much here.

## The idea

`after_rights_offers` buys the fund after the offer and sells it three months later.

- **Bought:** at the close of the 15th trading day after the offer ends. By then the new shares should have been delivered and counted in the asset value.
- **Sold:** at the close 60 trading days later.
- **Size:** a quarter of the account in each fund, at most four at once, first come first served.
- **The gain** is the change in the price divided by the asset value of a share, less costs. It is what a holder earns beyond the fund's own assets.

## Options considered

1. Measure the fund against its own assets. Chosen: the idea is about the price of the wrapper. The assets differ too much for one market yardstick.
2. Buy on the day the offer ends. The new shares are not yet in the asset value then, which would look like a gain that nobody earned.
3. Buy only funds with a large discount. That would be a second rule and would leave too few offers.

## The data

- **Offers:** SEC prospectuses found by text search, from 2005 to 2026. `docs/evidence/ADR-586/offers.csv` lists them with the filing number and the day the offer ends.
- **Prices and asset values:** daily closes from Yahoo, without dividends added back, because a payment lowers the price and the asset value alike. `docs/evidence/ADR-586/build.py` makes the table. It stays outside the repository and is registered by checksum.

| Counted without looking at gains | |
|---|---|
| Offers found | 132 |
| Left out: the fund has no price at Yahoo today | 24 |
| Left out: no price or asset value on one of the two days | 22 |
| Left out: three months are not over yet | 5 |
| **Usable offers** | **81** |
| Bought before the tested months | 1 |
| Fit in the account | 75 |

**What I have seen already.** The price fall during one offer of 2026, from a news article. The change in price against asset value in 3,225 other three-month windows, all at least 200 days from any offer in the list with prices; I used them to size the noise. No price or gain after any of these offers.

**Known flaws.**

- **24 offers are missing because the fund is gone.** Some were bought out near asset value, others did badly. The result covers survivors.
- The text search misses some offers. The end day is the one in the prospectus; a later extension is not seen. A purchase could then fall before the true end.
- A holder still carries the fund's assets, which can fall. The test does not measure that risk.
- Yahoo rewrites old prices after a merger of shares, but not always the asset values. DHY and ACP merged their shares in 2026, so their discounts at the purchase look absurd. The change while held is not touched, because no fund split or merged its shares in that time.
- Yahoo's asset values may contain errors. I will list the largest gains and losses and check them against filings, but not remove any.

## The test, run once from January 2006 to November 2026

- **Costs:** 0.4 % for both trades together.
- The gain is counted in the month of the sale, in points of the account. Months without a sale count as zero.
- **Supported** if the average month is above zero with a p-value of 0.05 or less, and above zero in both halves.
- **A lead** only if the p-value is also below 0.05 / 231, for all ideas tried, and the gain is at least 0.5 points a year.

**Chance of a pass,** with made-up gains that vary as much as in the other windows:

| Real gain an offer, after costs | Supported | Lead |
|---|---|---|
| 0 % | 5 % | 0 % |
| 1 % | 29 % | 0 % |
| 2 % | 73 % | 0 % |
| 3 % | 94 % | 3 % |
| 4 % | 100 % | 11 % |

- **A lead is out of reach** unless the gain is far above 4 %. The test can only say whether the idea deserves a forward record.
- **What to expect:** I put the chance of support at one in three. The prospectus tells everybody when the selling ends.
- I read the reviewer's notes in a separate step before the run.

## Consequences

- I will not try other days, sizes or groups of funds on this table.
- No pool, gate, threshold, schedule or paper book changes, and no order follows.
- To reverse, delete the module, script, tests and evidence. The finding stays.
