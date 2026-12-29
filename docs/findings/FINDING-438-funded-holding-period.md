# FINDING-438 — Cash interest changes the next trade

**An unchanged 50% target can require a purchase even when the stock
price is flat.** In a two-interval illustration, interest on cash creates
a second purchase of $49.95 per $10,000 of starting capital. Charging a
fee on changes in target weights alone misses that trade. This matters
when comparing an investment that holds cash with a fully invested index.

## Where the existing calculations end

[ADR-506](../adr/ADR-506-labour-batch.md) already funds each trade and
marks security weights after returns. Its helper leaves cash flat and
stops before liquidation. That is enough for its specified monthly marks.
[ADR-417](../adr/ADR-417-evaluate-published-quality-value-portfolio.md)
funds entry and liquidation for a single purchase. Neither provides a
dated sequence with cash interest, rebalancing and final cash together.

The [ADR-515 account](../adr/ADR-515-funded-holding-period.md) reuses
the first solver and checks the no-rebalance case against the second.
It takes targets at openings, then total returns and cash rates indexed
by the corresponding closes. Both a future portfolio and its benchmark
need their own account over the same intervals.

## Fixed synthetic comparison

Start with $10,000. Assume 10 bp per dollar bought or sold and liquidate
after the second interval. These returns cover both intervals together.

| Target and interval returns | Gross | Net | Purchases plus sales | Fees | Worst drawdown |
|---|---:|---:|---:|---:|---:|
| 100% stock, +20% then flat | 20.0000% | 19.7602% | $21,978.02 | $21.98 | −0.1000% |
| 50% flat stock, cash flat | 0.0000% | −0.1000% | $9,995.00 | $10.00 | −0.1000% |
| 50% flat stock, cash +2% then flat | 1.0000% | 0.8986% | $10,094.90 | $10.09 | −0.0505% |

In the last row the first purchase leaves $4,997.50 in cash. The cash
earns $99.95. To restore equal weights, buy half the gain divided by
1.0005 to allow for the fee. The final sale covers $5,047.45 of stock.
Cash itself incurs no sale fee. The 2% rate is illustrative per interval.

For the all-stock row, the prior ADR-499 calculation gives $11,990
before liquidation. Buying only what the initial capital can fund gives
$12,000 / 1.001 = $11,988.01. The difference is 1.988 bp of starting
wealth, above the predeclared 1 bp comparison. The legacy calculation
subtracts the fee after earning the return on full starting capital.
The difference can change sign when the stock falls. A further $11.99
goes to the final sale. The gross-to-net gap exceeds the direct fees
because the purchase fee also forgoes investment gains.

## Limits and reproduction

From `backend/` run
`uv run pytest tests/unit/test_funded_period.py tests/unit/test_funded_returns.py`.
The tests compare gross and net wealth, fees, turnover and drawdown to
a funded hold, check an independent one-security cash ledger and reject
missing selected payoffs. The account cannot verify when a target was
known, whether sessions were omitted or whether trades would fill.

Zero new strategy trials, zero market observations and no new inference
about past performance. The 138-idea ledger and frozen accounts stand.
Use the companion only under a future protocol that fixes the cash proxy,
dates, costs, universe and investable benchmark before measuring returns.
