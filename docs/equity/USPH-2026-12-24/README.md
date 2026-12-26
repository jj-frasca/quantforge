# U.S. Physical Therapy, Inc. (USPH): 2026-12-24

**View: its hospital agreements are working, but the price already assumes more of them; wait for about $45 to $73.** At $97.77 (2026-12-24) the base case returns about −0.1 % a year for three years, against an assumed 8 % for the index.
If wages outrun rates again, the loss is 26 % to 40 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

The company owns most of about 800 physical therapy clinics together with the therapists who run them. It also sells injury prevention services to large employers, about 15 % of revenue. Medicare and Medicaid paid 36 % of its therapy revenue in 2025.

| $M | 2022 | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|---|
| Revenue | 553 | 605 | 671 | 781 | 838 |
| Operating profit | 57 | 51 | 63 | 87 | 76 |
| Net income | 32 | 28 | 31 | 40 | 30 |
| Cash from operations | 59 | 82 | 75 | 75 | 89 |

- **Two hospital groups now bill for 72 of its clinics.** Hospitals are paid more for the same visit. They brought in $25M last quarter, and the average price of a visit rose by $5 to $111.
- **More agreements are being discussed**, but none has been signed since February.
- **Visits keep growing**, by 8 % last quarter. Older clinics' revenue grew 6 %, which includes the higher hospital rates.
- **Its own staff's health costs hurt.** They are $7M higher this year, and the company warned that the fourth quarter may also be high.
- **The fall in reported profit is mostly bookkeeping.** Changes in the expected cost of past purchases added $11M last year and took off $3M this year. Without such items, profit for the nine months rose 2 %.
- **Partners' shares cost real money.** It paid them $17M of profit and spent $23M buying some of them out this year. Their remaining stakes are carried at $357M.
- **Debt rose** from $162M to $247M this year. It bought clinics, bought out partners and bought back shares.
- **Medicare rates should rise in 2027.** The company's first estimate was 0.7 %. Congress has since passed a bill that adds about 2.4 % for one year; it was awaiting the president's signature in the latest reports I found.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | +4.5 % | +9 % | +12 % |
| Owner earnings margin (6.3 % today) | 5.3 % | 7.3 % | 8.3 % |
| Price ÷ owner earnings at the end | 15 | 21 | 24 |
| Value per share | $37 | $97 | $141 |
| **Return a year from $97.77** | **−27.5 %** | **−0.1 %** | **+13.1 %** |
| Highest price today that earns 10 % a year | $28 | $73 | $106 |

**The trend most likely to break the base case** is wages rising faster than rates. Sales grow 3.5 % a year and the margin drops to 4.2 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Wages outrun rates again, exit multiple 14 | −39.8 % | $16 |
| Wages outrun rates again, exit multiple 21 | −26.0 % | $30 |
| Base business, exit multiple 14 | −14.9 % | $45 |

They are in `inputs-wages.json`, written before either file was run.

- **Today's 6.3 %** is about $53M: the company's own profit measure for the last 12 months, about $100M after partners' share, less pay in shares, spending on clinics and tax.
- **That is lower than the simple history in `margins.json`**, which averages 10 % because it leaves in the partners' share.
- **The bad case's 4.2 %** is a fall of about 2 points. Operating profit fell from 14.3 % of revenue in 2021 to 8.3 % in 2023, so this has happened before.
- **The multiple of 21** is lower than today's 32.
- **I take off $120M to $240M** for buying clinics and partners' shares over three years.
- **Few similar companies did as well as the base case.** It needs yearly owner earnings to reach 1.5 times today's figure in three years. In the past, 27 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).

## Compared with Concentra

[Concentra](../CON-2026-12-24/README.md) also treats injuries, but employers' insurers pay it instead of Medicare. It earns about twice the operating margin, costs 25 times owner earnings against 32, and returns +4.4 % a year in its base case. **U.S. Physical Therapy grows faster but costs more for each dollar earned.** Its advantage is lower debt.

## What would change the view

**It becomes attractive if** the price is near $45, where even a multiple of 14 earns 10 %. It also does near $73 if two more hospital agreements are signed and its own profit measure is heading above $120M a year.

**The base case is broken if** any of these happens:
- insurers or Medicare stop paying hospitals more than clinics for the same therapy;
- a hospital partner leaves or renegotiates its 10-year agreement;
- the company's own profit measure for 2026 comes in below its $102M to $106M forecast.

**Next review:** February 2027, with full-year results and the first forecast that includes both hospital agreements.

## Limits

- The company does not say how much profit the hospital agreements bring.
- That payers could end the higher hospital rates is my own concern. The company says it has heard of no objection.
- Partners can ask to be bought out, so spending on their shares may be higher than I assume.
