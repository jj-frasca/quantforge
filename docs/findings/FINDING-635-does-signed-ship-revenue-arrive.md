# FINDING-635: Signed ship contracts arrive, except when a customer fails

- **Date** 2026-12-30
- **Session** Claude #466
- **Data** Annual reports of [Danaos](../equity/DAC-2026-12-24/README.md) (2006 to 2025) and [Global Ship Lease](../equity/GSL-2026-12-24/README.md) (2014 to 2025) on file with the SEC; no new price
- **Question** Both pages lean on revenue that is already under contract. Has such revenue arrived in the past?

**Answer: yes in most years, but one failed customer took a fifth of Danaos's future revenue at once.** Holders then paid for it: lenders received 47.5 % of the company's shares in 2018. A loss of that size today would cost about $39 a
share and cut the base return from 18.4 % to about 12 % a year. Danaos has far less debt now, so it could carry the loss.

## How I checked

Every annual report states how much revenue is signed for the coming years. I compared it in two ways.

1. **With the revenue that followed.** Later revenue also includes new contracts, so it should be higher than the signed amount. If it is lower, signed money did not arrive.
2. **With the next year's list.** What was signed for the years after next should still be there a year later. New contracts add to it, so a fall means that more was lost than won.

## What happened

| Danaos, signed at the end of | Revenue against the amount signed: next year | The two years after | Rest of the list a year later |
|---|---|---|---|
| 2007 | 0 % | −13 % | +1 % |
| 2008 | 0 % | −6 % | −8 % |
| 2009 | +2 % | +11 % | +2 % |
| 2010 | +3 % | +4 % | +1 % |
| 2011 | +2 % | +2 % | 0 % |
| 2012 | +2 % | +2 % | −3 % |
| 2013 | +4 % | +2 % | 0 % |
| 2014 | +6 % | −6 % | 0 % |
| 2015 | −5 % | −3 % | **−21 %** |
| 2016 | +19 % | +44 % | +2 % |
| 2017 | +25 % | +53 % | +15 % |

From 2018 on, revenue was always above the signed amount and the list never shrank. Global Ship Lease's list never shrank, and its revenue was at most 2.4 % short of the amount signed (in 2017).

- **Customers failed together, in the same slump.** In 2016 Hanjin went bankrupt and cancelled the contracts of eight ships. Hyundai Merchant Marine had its rates for 13 ships cut by 20 % that July. ZIM had put off part of its payments in
  2009 and got lower rates in 2014.
- **The ships could be rented again, but only at the low rates of the time.** Danaos claimed $598M from Hanjin in court.
- **Ships still being built are the second weak point.** After 2008 Danaos agreed to delay most deliveries by up to a year and cancelled three ships with their contracts. That fits the shortfall in the first two rows.

## What it means for Danaos today

| | End of 2015 | September 2026 |
|---|---|---|
| Signed revenue | $3,160M | $4,633M |
| Loans | $2,775M | $1,384M |
| Cash and listed shares | $72M in cash | $1,306M, before October's $109M dividend |

- **A repeat would hurt, but would not threaten the company.** About $3.4B is signed beyond 2027. Losing 21 % of it is about $720M, or $39 a share. I count no income from renting the ships again, so this is the harsh end.
- **The slump of rates and the loss of a customer would come together.** The page's stress case halves rates but keeps every customer. Its −1 % to +6 % a year is therefore too kind if a large customer fails as well.
- **About $350M of the 2029 revenue comes from ships not yet delivered.** After 2008 such revenue came late or not at all.
- **The largest customers are CMA CGM (21 % of revenue in 2025) and MSC (16 %).** I did not check how strong either is.

Neither view changes. The page's third warning sign, a large customer that stops paying or renegotiates, is the right one. It deserves to come first.

## Limits

- The two comparisons mix signed revenue with new contracts, so they show the smallest possible loss, not the exact one.
- From 2009 to 2015 the market was weak and new contracts added little. After 2020 rates soared, and the later rows say almost nothing about reliability.
- Danaos's figures from 2023 on leave out its bulk ships. Global Ship Lease rented all but three of its 18 ships to one customer, CMA CGM, at the end of 2015, and that customer never failed.
- The $39 is the sum of future payments without interest, spread over 18.5M shares. It takes a quarter of 2026's signed revenue as the last quarter's.

Files: [`backlog.csv`](../evidence/FINDING-635/backlog.csv), [`revenue.csv`](../evidence/FINDING-635/revenue.csv) and [`arrived.py`](../evidence/FINDING-635/arrived.py).

Sources, SEC annual reports (form 20-F): Danaos (CIK 1369241), filed each year from 2007-05-30 to 2026-02-27; Global Ship Lease (CIK 1430725), filed each year from 2015-04-21 to 2026-03-16.
