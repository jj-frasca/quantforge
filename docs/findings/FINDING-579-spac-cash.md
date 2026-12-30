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

## Can a replacement be bought before the trust pays?

**30 December 2026 · Execution review using invented transactions only**

The reported 1.8 points are a modeled spread over bills. A funded account
could not necessarily earn it alongside futures. The [monthly simulation](../../backend/app/research/lab/spac_cash.py)
frees slots for payments anywhere in a month before considering purchases
at that month's first observed prices. Then it divides the month among
all positions with a return, including both the exiting and entering shares.

A check through `trades` and `account` illustrates the timing. Give every
company a $10 trust value dated 31 December 2019, known on 28 January
2020. Set bill returns to zero. All observed closes are $9.50.

| Invented group | Observations | Exit information |
| --- | --- | --- |
| First 40 | 31 January, 3 and 28 February | Stop 20 March, paid $10 on 31 March |
| Next 40 | 28 February and 2 March | Stop 10 July, no known payment |

February buys the first 40 at 2.5% each. March includes **80 returns at
1.25% each**. The second group gets half the account on 2 March, even
though the first group receives its cash on 31 March. No sale of half
the original shares, interim borrowing or settlement cost appears in the
ledger. The count measures positions contributing during a month. It
cannot establish simultaneous exposure.

The March calculation before the separate futures charge is

    0.5 × (10 / 9.50 − 1 − 0.001) + 0.5 × (−0.002) = 2.4816%.

A second check kept one company, just the January and 3 February prices,
and no payment date or payoff. A 28 February stop prevented the 3 February
purchase. A 2 March stop allowed it. Both observations preceded either
ten-day exclusion period. The decision uses the eventual stop month when
payment is missing. Establishing whether it was knowable requires a
timestamp for the announcement.

These examples establish a funding and information requirement. They do
not identify affected historical trades, the direction of bias or a revised
score. A future independent evaluation would need dated exit notices,
shares held, cash available on each purchase date and actual settlement
dates. The original trial remains closed.
