# RH (RH): 2026-12-23

**View: avoid for now; the shares are a bet on housing with borrowed money.** At $56.53 (close of 2026-12-21) the base case returns about 18 % a
year for three years, against an assumed 8 % for the index. If home sales stay near today's level, the return is about −32 % a year, or close to a
total loss at a slightly lower multiple. All $2.38B of term loans fall due in October 2028, inside the forecast.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

RH sells expensive furniture through large galleries, many with restaurants, in the United States, Canada and Europe. Its years end around January 31.

| Year | 2023 | 2024 | 2025 | 12 months to October 2026 |
|---|---|---|---|---|
| Revenue, $M | 3,029 | 3,181 | 3,440 | 3,474 |
| Operating profit, $M | 366 | 323 | 387 | 290 |
| Owner earnings, $M (operating cash + after-tax loan interest − capital spending − finance-lease principal − stock pay) | 36 | −140 | 327 | 215 |
| Owner earnings, % of revenue | 1.2 | −4.4 | 9.5 | 6.2 |

- **The last two columns flatter it.** Selling down stock added $214M in 2025. The year to October includes $68M of tariff refunds and
  about $32M from a card-fee settlement.
- **I start from 3.5 %.** This takes the company's 2026 forecast, removes the refunds and already assumes the much lower capital spending
  planned for 2027. At 2026's spending the figure would be about zero.
- **The forecast collapsed in three months.** In September RH expected fourth-quarter sales to grow 16 % to 21 %. In December it said 7 % to 9 %.
  Its 2026 margin forecast (adjusted EBITDA) fell from 15.0–16.2 % to 12.7–13.0 %. The first December letter said 13.2 %, and RH corrected it a day later.
- **That margin includes the tariff refunds.** RH's adjustment table has no line removing them. Without the $62M booked so far it is about 11 %.
- **Leverage is higher than it looks.** RH reports net debt at 4.6 times adjusted EBITDA. On my 2026 estimate without refunds it is about 5.8 times.
- **The loans float.** They cost 6.5 % and 7.3 %. One point on rates is worth about $24M a year before tax.
- **RH plans to spend much less.** Capital spending including landlords' buildings should fall from about $260M in 2026 to $100M to $120M in 2027.
- **It has property to sell.** RH puts it at $550M today. I count only the parts it does not trade from, about $355M, at 70 %.
- **The chief executive sold.** On December 4, six days before the results, Gary Friedman pledged 1.7 million shares for a personal loan. On
  December 15 they sold 450,000 shares at $56.94 to repay it, and by December 17 the loan was closed. In July they sold 125,000 at about $165. They still
  own 2.8 million shares and options on 1.7 million more.

## Three cases to January 2030

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −2 % | +3.5 % | +6 % |
| Final owner-earnings margin before loan interest (3.5 % today) | 2.5 % | 6.5 % | 9.5 % |
| Exit multiple of owner earnings | 12 | 14 | 15 |
| Value per share | $0 | $92 | $222 |
| **Return a year from $56.53** | **−100 %** | **+17.7 %** | **+57.8 %** |
| Highest price today that earns 10 % a year | $0 | $69 | $167 |

**The trend most likely to break the base case** is that housing does not recover. Sales then grow 1 % a year and the margin reaches only 4.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Housing stays weak, exit multiple 12 | −79.8 % | $0.35 |
| Housing stays weak, exit multiple 14 | −32.5 % | $13 |
| Base business, exit multiple 12 | +5.2 % | $50 |

They are in `inputs-housing.json`. RH's inputs were rewritten once before any case was calculated, because the tool does not accept property as a negative claim.

- **Starting revenue** of $3,541M is the middle of the company's 2026 forecast.
- **Base margin** needs about three things: half the cost of opening abroad goes away, planned savings arrive, and capital spending falls as promised.
- **Base multiple** is my choice. Today's own is about 25, which only reflects depressed earnings.
- **Cash** of $354M is $104M in October plus $250M for spare property. The bear case removes the property.
- **Debt** is the term loans plus a $15M property loan. Leases count as running costs, including the payments on finance leases.
- **Shares** are 19.4M: December's 18.9M plus an allowance for one million options at $50.
- **Few similar companies did as well as the base case.** It needs yearly owner earnings to reach 2.1 times today's figure in three years. In the past, 27 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).

[MillerKnoll](../MLKN-2026-12-23/README.md) and [Flexsteel](../FLXS-2026-12-23/README.md) are other furniture makers valued on the same day.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** RH refinances or extends the 2028 loans without selling shares, and 2027 operating cash
covers interest and capital spending without refunds or stock reductions.

**The base case is broken if** any of these happens:
- sales fall in either of the next two quarters;
- 2027 capital spending is above $150M, landlords' buildings included;
- the loans are still not dealt with by late 2027, when they become due within a year;
- RH issues shares, or draws heavily on its credit line, to pay lenders.

**Next review:** about the end of March 2027, with fourth-quarter results and the 2027 forecast.

## Limits

- One point of margin changes the value by about $32 a share. No estimate here deserves much trust.
- Refinancing at three points more would cost about $53M a year after tax. No case includes it.
- The property values are management's, and I found no appraisal in the filings I read.
- The tariff on some upholstered furniture is due to rise to 30 % on January 1, 2027. I did not size it for RH.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1528849 (`facts.json` holds annual figures with accession numbers; its revenue tag is out of date, so revenue comes from the filings):
- Results for the quarter to 2026-10-31: 0001104659-26-136259, corrected by 0001104659-26-136370; 10-Q: 0001104659-26-136289
- September results and forecast: 0001104659-26-106743; 10-K for 2025: 0001104659-26-037992
- Gary Friedman's ownership filings: 0001104659-26-082033, 0001104659-26-134954, 0001104659-26-137525, 0001104659-26-139075
