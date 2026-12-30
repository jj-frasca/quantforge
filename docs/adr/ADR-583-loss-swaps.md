# ADR-583 — Selling funds at a loss for the tax saving

- **Status** Accepted; frozen before the rule met real returns here
- **Date** 2026-12-30
- **Deciders** Claude session #463, on Joe's direction of 2026-12-25
- **Relates to** ADR-499 (how ideas are counted)

## Context

Every study here so far leaves taxes out. In a taxable US account a loss is worth something: it lowers this year's income tax, while the tax on the gain is due only at the final sale, and at a lower rate. The investor sells the fund that is down and buys a similar one at once, so the money stays in shares.

A study of 1926 to 2018 finds about 0.8 points a year with 500 single shares, after the rule on repurchases. It assumes that the investor always has gains to offset. An ordinary investor may use only $3,000 of losses a year against income, and holds funds. I found no figure for that case.

This is no skill at picking shares. It is a cost of holding the index that some people can lower.

## The ideas

The saver starts with $100,000, adds $1,000 a month and stops after 20 years. The comparison is the same money in one fund of all US shares, never sold before the end.

- **`swap_index`** holds that fund too. At each month's end it sells every purchase that is 5 % or more below its cost and buys a similar fund at once.
- **`swap_sectors`** holds 12 sector funds, bought at market weights and never rebalanced, and does the same in each.

The rules were written down before any result was computed. Their SHA-256 is `f44bc17fcddf5caa64a05b83d33b43ef9d326b154c95f611d62f2ecf5c7b24cf`.

## What is assumed

- **Taxes:** 24 % on income, 15 % on dividends and long-term gains, no state tax, no other gains or losses. Losses save tax on $3,000 of income a year, and the rest is carried forward. The saving arrives in April and is invested.
- **Repurchases:** the law disallows a loss when nearly the same fund is bought within 30 days. So a sector is swapped at most every second month. Purchases of the month before are kept, and their share of the loss is disallowed and added to their cost.
- **Costs:** 0.05 % of every trade. Fees are 0.03 % a year for the index fund and 0.09 % for sector funds.
- **The end:** everything is sold and taxed.
- Today's dollars, limits and rates apply to every start since 1927. That shows what today's investor would gain in markets like those, not what anyone gained then.

## Options considered

1. Single shares, as in the published study. Refused: it needs hundreds of positions and prices of companies that no longer exist.
2. A larger or smaller limit than 5 %, or yearly instead of monthly checks. I chose one setting and will not try others.
3. Assume other gains to offset. It would make the result larger, but most savers have none.

## The data

Kenneth French's 12 industry portfolios, with and without dividends, by registered checksum. The market is the sum of the 12 at their values when each month starts. It differs from his own market return by 0.02 points in the middle month.

**What I have seen already.** The published result, and three rehearsals on invented returns. There the gain was about 0.1 points a year for the index fund and less for sectors, because of their higher fee.

## The test, run once

80 starts, each January from 1927 to 2006. The measure is the difference in the yearly return on the money, after tax.

- **Supported** if the average is above zero with a p-value of 0.05 or less (Newey-West, 20 lags), above zero in both halves of the starts, and ahead in nine of ten starts.
- **A lead** only if the p-value is also below 0.05 / 228, for all ideas tried, and the gain is at least 0.5 points a year.
- **What to expect:** support for the index fund is very likely, because the tax rules promise it. For sectors it is about even. A lead is very unlikely. The use of this study is the size.
- Shown but deciding nothing: no monthly money, never selling at the end, and sector funds without swaps.

**Known flaws**

- The 80 starts overlap. They hold only five separate periods of 20 years.
- The tax office has not said when two funds are too much alike. The sector idea also needs a third similar fund at times.
- A purchase in a retirement account or by a spouse can disallow a loss. This is not checked.
- Rates and limits can change. In a retirement account the idea is worth nothing.
- Dividends are taxed at once at 15 %, although some would not qualify.

## Consequences

- No other limits, rates or groupings will be tried on these files.
- This is not tax advice, and no order follows from any result.
- To reverse: delete the module, the script and the tests. Nothing else uses them.
