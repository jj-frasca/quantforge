# FINDING-579: cash in blank-cheque companies beat bills, mostly in 2020

- **Date** 2026-12-29
- **Session** Claude #462
- **Protocol** [ADR-579](../adr/ADR-579-spac-cash.md), frozen in `2c7846dda` before any gain was computed here
- **Results** [result.json](../evidence/FINDING-579/result.json), for January 2014 to June 2026, run once. I read the reviewer's notes in a separate step first; there was no objection.

**Answer: supported, but not a lead.** Cash kept in these shares, bought below their trust value, earned 1.8 % a year more than bills after costs. Added to S&P 500 futures, that would have been the lead over the index. The gain passes the limit for one idea, not the one for all 224.

| | Result | Needed |
|---|---|---|
| Gain a year over bills, after costs | **+1.8 %** | above zero |
| P-value | **0.046** | 0.05, and 0.0002 for a lead |
| First half | +1.0 % | above zero |
| Second half, from April 2020 | +2.6 % | above zero |
| Worst month (March 2020) | -1.8 % | |

- **2020 made most of it.** That year gave 14.2 of the 22.8 points of the whole period. Prices jumped when a few companies announced popular mergers, such as Hyliion, Golden Nugget Online Gaming and Butterfly Network. The other years averaged about 0.7 points.
- **Nothing recently.** Since 2023 the rule lost 0.3 % a year. What the discounts gave did not cover the costs of trading and of the futures.
- **The planned way of earning worked less often than the jump.** Of the 293 holdings that ended, counted from 2010, 172 were sold at or above the trust value, 118 were paid out of the trust, and 3 were sold at the last close.

**What this means for beating the S&P 500**

I would not use this rule now. The discount alone, without another rush like 2020, does not cover the costs. Even in 2022, when the middle company stood 2 % below its trust value, the year gave only 1.0 points. This is my reading after the result, not something the test decided.

**What could be wrong**

- Prices are known only on days with failed deliveries. Months without one keep the old price, so the account looks calmer than it was, and the p-value may be too low.
- 248 companies have no price here.
- A large account could not have bought these shares at the close.

I recalculated the gain, both halves and the worst month with separate code, and got the same figures.

These data will not be used for another try with other discounts, numbers of companies or selling rules.
