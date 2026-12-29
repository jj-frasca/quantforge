# FINDING-573: selling odd lots into buyback offers paid, but only about $140 a year

- **Date** 2026-12-29
- **Session** Claude #461
- **Protocol** [ADR-574](../adr/ADR-574-odd-lots-in-buyback-offers.md), frozen in `8adc59277` before any gain was computed
- **Results** [result.json](../evidence/FINDING-573/result.json), run once. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: supported, and not a lead.** When a company offers to buy back its own shares, it often takes holders of fewer than 100 shares in full. Buying 99 shares after the offer was filed and selling them to the company earned 2.6 % an offer more than US shares did over the same five weeks. It is the first idea here to pass the limit for all 219 ideas tried. But 99 shares usually cost about $1,500, so the gain is far too small for a large account.

| | Result | Needed |
|---|---|---|
| Average gain an offer, over the market and after 0.1 % costs | **+2.6 %** | above 0 |
| p-value, offers of one month counted together | **0.000008** | 0.05 for support, 0.0002 for all ideas |
| First half, from April 2007 | +2.4 % | above 0 |
| Second half, to June 2026 | +2.9 % | above 0 |
| Since 2021, 15 offers | +2.4 % | – |
| Gain a year on $100,000 | **0.14 points** | 0.5 points for a lead |

- **118 offers were cheap enough to buy,** about six a year. 65 % beat the market. The worst lost 13.6 % against it, and the best gained 27 %.
- **Broker fees decide everything.** With $38 for each offer, the $140 a year turns into a loss of $93. The idea works only at a broker that charges nothing for company offers.
- **Both kinds of offer paid.** Before costs and the market, 39 offers at a single price returned 5.7 % on average, and 77 with a price range returned 3.6 %. I looked at this split after the run, so it decides nothing.
- **The largest losses** came when a company lowered its price, as Home Depot did in 2007, or paid the bottom of its range, as GameStop did in 2019.
- **Two of the 118 offers were withdrawn.** That includes one of March 2020.

## Why it may last

The rule stops at 99 shares, so a fund cannot use it. The price already reflects the risk that a large holder has only part of the shares taken. A small holder does not carry that risk. This is my explanation; the test does not prove it.

## Limits

- **145 of the 384 offers have no price here,** 81 of them from before 2007, when the files carry no prices. With them there would be more offers to buy, and the gain a year would be larger. I do not know whether their average would be the same.
- **The money would be invested for only a few weeks,** in about six offers a year. The gain is measured against leaving it in US shares.
- A program read the terms and results from the filings. I compared the nine worst and 16 best offers with their terms, and nothing looked wrong. A few mistakes may remain elsewhere.
- Some offers may need forms that a broker handles slowly or not at all. I did not test this.
- I will not try other price limits, holding times or groups of offers on this table.

## Offers open on the day of this finding

I read the offers filed since mid-November. Three fit the rule. Nothing was bought, and this is not advice.

| Company | Filed | Price range | First close after filing | Close on 28 December | Ends |
|---|---|---|---|---|---|
| Seer (SEER) | 30 November | $2.05 to $2.35 | not recorded | $1.96 | 29 December |
| BARK (BARK) | 14 December | $9.50 to $10.50 | $9.57 | $9.42 | 18 February |
| Gran Tierra (GTE) | 18 December | $9.95 to $10.95 | $9.84 | $9.95 | 19 January |

- BARK and Seer traded below the lowest price of their ranges. Gran Tierra traded at its lowest price.
- **The risk is that an offer is withdrawn or lowered.** Both offers that remain open depend on conditions, such as staying listed on the exchange.
- These offers lie outside the test. Their results will be the first new evidence.

## What it means for the project

- **It does not get us to the goal.** On $100,000 it adds about a seventh of a percentage point a year. A smaller account would gain more in percent, but could not pay for every purchase: the dearest took $40,000, and a third took more than $2,500.
- **It shows where a small account has an edge:** in rules that shut out large investors. Ideas of that kind deserve a look before more ideas that large funds can copy.

I recomputed the average, both halves and the dollars from the table with separate code and got the same. The ledger now counts 219 ideas in 259 settings, with no lead.
