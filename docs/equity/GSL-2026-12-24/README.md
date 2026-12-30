# Global Ship Lease (GSL): 2026-12-24

**View: follow, but prefer Danaos; it costs about four times earnings, and its ships are old.** At $42.05 (close of 2026-12-24) the base case returns about 13.5 % a year for three years, against an assumed 8 % for the index.
If charter rates halve when today's contracts end, the loss is 3 % to 8 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

The company owns 71 mid-sized and smaller container ships and rents them to shipping lines at fixed prices. Maersk pays 29 % of revenue, CMA CGM 20 % and Hapag-Lloyd 19 %.

| | 2023 | 2024 | 2025 | Nine months of 2026 |
|---|---|---|---|---|
| Revenue, $M | 675 | 711 | 766 | 598 |
| Operating profit, $M | 343 | 379 | 435 | 295 |
| Cash from operations, $M | 375 | 430 | 528 | 327 |

- **Most of the next two years is fixed.** The company says that 98 % of ship days in 2027 and 74 % in 2028 are under contract.
- **After that, less is certain.** At the earliest end dates, contracts bring in $762M in the year to September 2027, $599M in the next and $406M in the third. The third year includes some new ships.
- **New contracts pay less.** Seven older ships were just rented again for profit before depreciation of about $5.6M a year each. The whole fleet earns about $7.6M a ship.
- **The ships are old.** The average is 18.7 years, 29 of 71 were built by 2004, and the company assumes a life of 30. At its own figure of $400 a ton, the fleet's scrap value is about $670M.
- **A broker valued the fleet at $3.5B** with its contracts, in December 2025. The whole company, with net debt, now costs about $1.8B.
- **It ordered 17 new ships in 2026 for about $1.5B.** 15 have contracts for about seven years, which should bring back about three quarters of their $1.3B cost. It still owes $1,302M, mostly in 2029, and has a $1.0B loan ready.
- **Debt is modest:** $638M, against $494M of free cash. $262M falls due within a year.
- **Insiders sold about 95,000 shares** from July to October, at $41 to $45. The chief executive sold 30,000 and kept about 16,000. The finance chief sold 50,000.
- **The chairman owns the firms that manage the ships** and collects fees from the company.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year, ships owned today | −13 % | −4 % | −1 % |
| Final owner-earnings margin before interest (57.5 % today) | 33 % | 50 % | 57 % |
| Exit multiple of owner earnings | 4 | 4 | 5 |
| Claims, $M | 409 | 109 | 109 |
| Value per share | $25 | $61 | $87 |
| **Return a year from $42.05** | **−16.2 %** | **+13.5 %** | **+27.3 %** |
| Highest price today that earns 10 % a year | $19 | $46 | $65 |

**The trend most likely to break the base case** is a glut of ships. Ships on order equalled 34.5 % of the world's container fleet at the end of 2025, mostly larger ships than these. If rates halve as contracts end, and ships on order lose 10 % of their cost:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Rates halve, exit multiple 3 | −8.4 % | $24 |
| Rates halve, exit multiple 4 | −3.0 % | $29 |
| Base business, exit multiple 3 | +7.6 % | $39 |

They are in `inputs-charter-rates.json`, written before either file was run.

**What if the market keeps its discount?** With the base business and dividends of $2.75 a year, the return depends on the price against book value in late 2029:

| Price as a share of book value | Return a year |
|---|---|
| 57 %, the low of the last five year ends | +2 % |
| 67 %, about the average | +6 % |
| 79 %, today | +11 % |

- **Starting revenue** of $772M leaves out accounting gains from contracts that came with purchased ships.
- **Starting margin** of 57.5 % is after dry-dock repairs, stock pay and revenue collected in earlier years.
- **The base multiple of 4** values the fleet in 2029 at about $1.4B, twice its scrap value. It will then be about 22 years old.
- **Ships on order are valued at cost.** Their revenue and the $1,302M still owed are both left out. In cash I count 75 % of the $193M already paid.
- **Cash** leaves out $141M that is restricted, because customers paid $148M in advance.
- **Claims** are the preferred shares, $109M, plus losses on ships on order.
- **Shares** are 37.5M. Up to 2.3M awards were granted in October 2025, and I count about 1.5M of them.

The comparison with Danaos is on [its page](../DAC-2026-12-24/README.md).

## What would change the view

**It becomes a stronger candidate if** most ships free in 2028 are rented for three years at more than $7M of yearly profit before depreciation, or the price is near $33.

**The base case is broken if** any of these happens:
- new contracts bring less than $4M a ship;
- a large customer stops paying or renegotiates;
- it orders more ships without contracts.

**Next review:** March 2027, with the annual report. The customer of four older ships may cancel their later contracts until 1 April 2027.

## Limits

- **Shipping is a cycle.** This company lost money every year from 2015 to 2018.
- The broker's $3.5B is a year old and falls as contracts run off. I do not rely on it.
- The five-year average margin in `margins.json`, 61.8 %, is above my starting margin. Those were unusually good years for ships, so I do not count on it.
- Growth, margins and multiples are my judgement. Prices are Yahoo closes.

## Second check

I tested signed contracts alone on 2026-12-24, with every ship sold when its contract ends. That would leave holders $41 to $51 a share over many years, worth $21 to $27 today at 10 % a year. The price is $42.05, so a third to a half of
it depends on renting ships again. The method and the comparison are on [Danaos's page](../DAC-2026-12-24/README.md). No input changed.

**Does signed revenue arrive? Added 2026-12-30:** since 2014 revenue was never more than 2.4 % below the amount signed a year before. But most ships were rented to CMA CGM, which never failed. Danaos lost a fifth of its contracts when a customer did. See [FINDING-635](../../findings/FINDING-635-does-signed-ship-revenue-arrive.md).

## Sources

SEC EDGAR, CIK 1430725 (`facts.json` holds annual figures with accession numbers):
- Report for the quarter to 2026-09-30 (contracts, fleet, orders, debt): 0001140361-26-043055
- Annual report for 2025 (broker value, scrap value, ownership): 0001140361-26-009637
- Insider sales: Forms 4 filed 2026-07-31 to 2026-10-15
