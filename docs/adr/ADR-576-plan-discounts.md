# ADR-576 — Buying new shares from companies at a stated discount

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #461, on Joe's direction of 2026-12-25
- **Relates to** ADR-574 (small holders' priority), FINDING-572 (the price source)

## Context

Many companies let their holders buy new shares straight from them. Most charge the market price. Some, mainly banks and property companies, take off 2 to 10 %. They limit how much each holder may buy, from $1,000 a month to $200,000 a quarter.

The limit keeps large investors out, so the gain could last. ADR-574 found that a similar rule paid, but far too little to matter. Here the limits are larger.

A study by Scholes and Wolfson from 1989 looked for profits in buying at such discounts and selling the shares again, and calls them large. I have read only its summary. It is old, and I know of no later test.

## The idea

`plan_discounts` buys in every plan it knows of that states a fixed discount of 2 % or more on cash purchases, and sells soon after.

- **When:** on the plan's own day each month or quarter. If the filing names none, the 15th.
- **How much:** the plan's limit, at most $25,000 a purchase and $100,000 a month, highest discount first.
- **Price paid:** the plan's formula, with closes. Usually an average of 1 to 14 days, less the discount.
- **Sale:** at the first close from the 5th to the 15th trading day after the purchase.
- **The rest of the time** the money is in US shares. It leaves them five trading days before the purchase.

## Options considered

1. Sell after a week. Chosen: the discount is the cause, and each day of holding adds only risk.
2. Keep the shares. That is a portfolio of small banks and property companies, a different idea.
3. Only plans with high limits. I would be choosing by what looks best today.

## The data

- **Plans:** 75 periods in 30 companies' plans, read from SEC prospectuses of 2006 to 2026. The list is in `docs/evidence/ADR-576/plans.csv`. A plan counts for a year after each prospectus, or until the next one or a known end.
- **Later reports of 14 larger plans.** I read them for early ends, before computing any gain. Harleysville National stopped its 10 % discount after three weeks. CapitalSource sold no shares through its plan from July 2008. Suffolk Bancorp's annual report says that cash purchases were at the market price, against its prospectus, so it is left out.
- **Prices:** Yahoo's closes for nine companies, which mostly agree with the SEC's. For the others, the closes in the SEC's failed-delivery files, which include companies that no longer exist.
- **Market:** Kenneth French's daily file, by its registered checksum.
- A check without gains finds 470 of 573 purchases with prices. The closes stay outside the public repository, by checksum.

**What I have seen already.** The plans' terms. While checking prices I saw the days with moves above 22 %, but no gain of any purchase.

**Known flaws.**

- **A company may have ended its discount without my knowing.** My reading of later reports found several such cases, and the smaller plans may hide more. That makes the result too good.
- **A plan may have bought in the market instead,** often without the discount. Filings rarely say when.
- 103 purchases have no price, mostly small companies and 2007.
- One plan (SBT Bancorp) was left out because its closes contradict each other. Another (First PacTrust) states no limit that I could find.
- For a single day's price, the last close within ten trading days stands in when that day has none.
- **Several plans say they may shut out anyone who buys only to resell.** The test keeps to one account and to each limit, but a company could still end it.
- The discount may be taxed as income. Taxes are left out here, as in every other test.

## The test, run once from January 2007 to October 2026

- **Costs:** 0.5 % of each sale, $25 and $0.12 a share, the highest fees I saw in a plan, and 0.1 % for leaving US shares and coming back.
- **The gain** is what the purchase earned over US shares on the same money and days, as a part of an account of $100,000. Months without a purchase count as zero.
- **Supported** if the average month is above zero with a p-value of 0.05 or less, and above zero in both halves.
- **A lead** only if the p-value is also below 0.05 / 221, for all ideas tried, and the gain is at least 0.5 points a year.
- **What to expect:** I put the chance of support at about six in ten, and of a lead at one in four. Most of the money goes in from 2009 to 2015, when banks needed capital, so the second half should be weaker.
- The reviewer's notes will be read in a separate step before the run.

## What it could mean today

In December 2026 I know of one plan with a high limit. Peapack-Gladstone takes up to $200,000 a quarter at 3 % off, since September 2026. BCB Bancorp's ended in August 2026. A supported result would say that such plans are worth watching for, not that they pay every year.

## Consequences

- I will not try other holding times, sizes, discounts or groups of plans on this list.
- To reverse: delete the module, the script and the list. Nothing else uses them.
