# Danaos (DAC): 2026-12-24

**View: follow closely; the cheapest result in this group, but holders have seen little of its cash.** At $150.70 (close of 2026-12-24) the base case returns about 18.4 % a year for three years, against an assumed 8 % for the index.
If charter rates halve when today's contracts end, it returns −1 % to +6 % a year. The shares have sold for less than half of book value at most year ends since 2019, and the return depends on that gap closing.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Danaos owns 78 container ships and rents them to shipping lines such as CMA CGM and MSC, mostly for several years at fixed prices. It also owns 11 large dry bulk ships.

| | 2023 | 2024 | 2025 | Nine months of 2026 |
|---|---|---|---|---|
| Revenue, $M | 974 | 1,014 | 1,042 | 812 |
| Operating profit, $M | 581 | 541 | 499 | 406 |
| Cash from operations, $M | 576 | 622 | 645 | 559 |

- **Much of the future is already signed.** Contracts bring in $1,013M in 2027, $954M in 2028 and $860M in 2029. About $350M of the 2029 figure comes from ships not yet delivered.
- **It has more liquid assets than loans.** Cash was $1,056M and listed shares $250M in September, against $1,384M of loans. It then paid a $5 special dividend.
- **It is spending heavily on new ships.** It has 28 container ships and 4 bulk ships on order. It has paid part of the price and still owes $1,783M. Most already have contracts, usually for about five years.
- **Little cash has reached holders.** Dividends and buybacks took 16 % of cash from operations from 2021 to 2025.
- **One family is in charge.** The chief executive's family trust owns 52 % of the shares, and also the company that manages the ships and earns fees from them.
- **The finance chief sold 25,000 shares** in December at $141 to $147, after receiving 25,000 in November. They still hold 50,000.
- **It also buys unrelated things:** 6.3M shares of the bulk shipper Star Bulk, and $50M for a gas project in Alaska.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year, ships owned today | −12 % | −4 % | −1 % |
| Final owner-earnings margin before interest (63 % today) | 42 % | 57 % | 63 % |
| Exit multiple of owner earnings | 4 | 5 | 6 |
| Losses on ships on order, $M | 500 | 0 | 0 |
| Value per share | $116 | $250 | $329 |
| **Return a year from $150.70** | **−8.4 %** | **+18.4 %** | **+29.7 %** |
| Highest price today that earns 10 % a year | $87 | $188 | $247 |

**The trend most likely to break the base case** is a glut of ships. Ships on order equalled 34.5 % of the world's container fleet at the end of 2025, and only 0.8 % of the fleet was idle. If rates halve as contracts end, and ships on order lose 10 % of their cost:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Rates halve, exit multiple 3.5 | −1.0 % | $110 |
| Rates halve, exit multiple 5 | +5.6 % | $133 |
| Base business, exit multiple 3.5 | +11.0 % | $155 |

They are in `inputs-charter-rates.json`, written before either file was run.

**What if the market keeps its discount?** The table assumes the base business, and that the shares sell for a fixed share of book value in late 2029. Dividends of $4 a year are included.

| Price as a share of book value | Return a year |
|---|---|
| 45 %, usual at year ends from 2022 to 2025 | −4 % |
| 55 % | +2 % |
| 67 %, today | +9 % |

**This is the main weakness.** The good base case needs the company to hand over its value, and so far it has mostly bought ships.

- **Starting revenue** of $1,070M is nine months of 2026 for a full year, less payments collected earlier.
- **Starting margin** of 63 % is after repairs in dry dock, stock pay and yearly fees, and before interest.
- **Multiples are low because ships wear out.** The fleet is 15 years old on average, and the company assumes a life of 30.
- **Ships on order are valued at cost.** Their future revenue and the $1,783M still owed are both left out. In cash I count 75 % of the $684M paid in advance.
- **Cash** of $1,690M is cash after October's $109M dividend, Star Bulk shares at today's price, 75 % of other listed shares and those advances.
- **Shares** are 18.5M, including November's grants.

## Compared with Global Ship Lease

| | Danaos | [Global Ship Lease](../GSL-2026-12-24/README.md) |
|---|---|---|
| Average age of container ships, years | 15.0 | 18.7 |
| Price as a share of book value | 67 % | 79 % |
| Contracted revenue in 2029 from ships owned today | about half of today's | about 45 % (year to September) |
| Cash returned to holders, 2021 to 2025 | 16 % | 17 % |
| Base case a year | +18.4 % | +13.5 % |
| Rates halve | −1 % to +6 % | −8 % to −3 % |

**Danaos is the better of the two.** Its ships are younger, its contracts longer and its price lower against book value. It is also the one with a controlling holder.

## What would change the view

**It becomes a stronger candidate if** it returns more than a third of its cash from operations for a year, or the price is near $130.

**The base case is broken if** any of these happens:
- new contracts of two years or more are signed at less than 60 % of the rates they replace;
- a large customer stops paying or renegotiates;
- it orders many more ships without contracts, or buys another unrelated business.

**Next review:** February 2027, with the annual report.

## Limits

- **Shipping is a cycle.** Danaos had too much debt after 2008, and its share count more than tripled in 2018 and 2019. Its revenue in 2020 was less than half of last year's.
- The company does not publish a broker's value of its ships, so I could not test book value.
- My estimate of 2029 revenue from new ships uses their contract rates and mid-quarter delivery dates.
- `margins.json` is empty, because the program does not find five usable years in the annual reports.
- Growth, margins and multiples are my judgement. Prices are Yahoo closes.

## Second check

I read the contracts, the managers' agreement and the insider filings again on 2026-12-24. No input changed.

**What if no ship is ever rented again?** I counted only signed contracts, paid for the ships on order, and sold every ship when its contract ends: old ones for scrap, new ones at 50 % to 65 % of cost.

| | Danaos | Global Ship Lease |
|---|---|---|
| Price today | $150.70 | $42.05 |
| Cash left for holders | $153 to $182 | $41 to $51 |
| The same, worth today at 10 % a year | $89 to $107 | $21 to $27 |

- **Signed contracts and scrap alone would return about today's price,** but only over many years. At 10 % a year they are worth 60 % to 70 % of it. The rest of the price depends on renting ships again.
- **Both companies come out alike on this test,** so Danaos's advantage rests on its younger ships and not on its contracts.
- **New contracts are still being signed.** The total rose from $4,308M in June to $4,633M in September, although a quarter of it was used up.
- **The family's management fees stay the same in 2027.** They rose about 16 % per ship in 2026, and $4.3M in nine months.
- Danaos has lent $60M to its manager as advances for running costs.
- Assumptions and results are in [contracts-only.json](../../evidence/container-ship-owners/contracts-only.json). The weight of its ships and the resale values are my estimates.

**Does signed revenue arrive? Added 2026-12-30:** since 2006 it mostly did, but when Hanjin failed in 2016 Danaos lost 21 % of its future contracts at once. A repeat would cost about $39 a share and cut the base return to about 12 % a year. The stress case above keeps every customer, so it is too kind if one fails. See [FINDING-635](../../findings/FINDING-635-does-signed-ship-revenue-arrive.md).

## Sources

SEC EDGAR, CIK 1369241 (`facts.json` holds annual figures with accession numbers):
- Report for the quarter to 2026-09-30 (contracts, fleet, orders, dividends): 0001104659-26-131377
- Annual report for 2025 (ownership, customers, industry): 0001104659-26-021574
- Possible separate listing of the bulk ships: 0001104659-26-115061
