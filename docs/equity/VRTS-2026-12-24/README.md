# Virtus Investment Partners (VRTS): 2026-12-24

**View: avoid; 4.4 times earnings, but debts and partners' claims are larger than its market value.** At $102.81 (close of 2026-12-24) the base case loses about 3.7 % a year for three years, against an assumed gain of 8 % for the index.
If net withdrawals run at 14 % of assets a year, the loss is 21 % to 31 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Virtus owns several fund managers. The largest, Kayne Anderson Rudnick, picks shares in high-quality companies and ran 36 % of assets in December 2025.

| Quarter to September | 2025 | 2026 |
|---|---|---|
| Assets managed, $B | 169.3 | 141.4 |
| Net client money, $B | −3.9 | −6.1 |
| Sales of funds and accounts, $B | 6.3 | 4.3 |
| Adjusted revenue, $M | 197 | 181 |
| Adjusted operating profit, $M | 65 | 52 |

- **Clients took out $28.3B net in a year,** 17 % of assets. Most of it left quality stock strategies, which have lagged.
- **Another $7B left in October.** One institution ended its mandate. It paid a lower fee than most.
- **What it owes adds up to about $790M,** against a market value of $700M: $411M of loans, $116M of later payments for purchases, and $259M for the shares that managers of its firms own.
- **Cash was spent on a purchase.** It bought 56 % of Keystone, a private-credit manager, in March for $199M in cash and up to $109M later. Cash fell from $386M to $187M.
- **The loan is not urgent.** Most of it runs to 2032 and only $4M a year is due before then.
- **New products are growing,** but exchange-traded funds and private credit are still small.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −12 % | −4 % | +3 % |
| Final owner-earnings margin before interest (20 % today) | 12 % | 18.5 % | 22 % |
| Exit multiple of owner earnings | 5 | 7 | 9 |
| Claims, $M | 330 | 375 | 420 |
| Value per share | $8 | $92 | $201 |
| **Return a year from $102.81** | **−56.9 %** | **−3.7 %** | **+25.0 %** |
| Highest price today that earns 10 % a year | $6 | $69 | $151 |

**The trend most likely to break the base case** is that clients keep leaving. Net withdrawals of 14 % of assets a year, a little less than last year's 17 %, cut revenue by 9 % a year and the margin to 15 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Withdrawals of 14 % a year, exit multiple 5.5 | −31.4 % | $25 |
| Withdrawals of 14 % a year, exit multiple 7 | −21.4 % | $37 |
| Base business, exit multiple 5.5 | −13.1 % | $51 |

They are in `inputs-withdrawals.json`, written before either file was run.

- **Starting revenue** of $670M is last quarter's adjusted revenue for a year, less 5 % for the lower assets at the quarter's end and $14M for October's lost mandate. The $14M is my guess.
- **Starting margin** of 20 % is an operating margin of 27 % after 25 % tax. It was 28.7 % last quarter.
- **Base multiple** of 7 is below today's 8.5, because assets are shrinking. At 8.5 the base case would return about 4 % a year.
- **Cash** of $347M is cash after bonuses, plus 75 % of its investments and of its stakes in funds it controls.
- **Claims** are the later payments and the managers' shares. All of their firms' profit is counted, so their stakes are deducted.
- **Shares** are 6.8M, including unvested stock.

## Compared with Artisan

[Artisan](../APAM-2026-12-24/README.md) is losing clients faster, but it has more cash than loans. The same withdrawals cost its holders 6 % to 12 % a year, and Virtus holders 21 % to 31 %. **The difference is what each one owes.**

## What would change the view

**It earns a fresh valuation, and may be attractive, if** net withdrawals fall below $2B a quarter for two quarters, or the price is near $50.

**The base case is broken if** any of these happens:
- assets fall below $125B;
- the operating margin falls below 25 % for two quarters;
- it borrows again to buy a manager or its own shares.

**Next review:** early February 2027, with fourth-quarter results.

## Limits

- **Debt makes every result sensitive.** One point of margin changes the value by about $9 a share.
- Its adjusted earnings per share include tax savings from past purchases. I leave those out, which makes my figures lower than a simple price-to-earnings ratio suggests.
- `margins.json` includes trades inside funds it controls, so its yearly figures jump around.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

The peer agent replayed the arithmetic and checked the claims on 2026-12-24. The claims of $375M match the September report. No input changed.

- **I counted $29M of investments that belong to a staff retirement plan.** Without them the base case loses about 4.9 % a year, not 3.7 %.
- $15M of the borrowing is due in 2030, not 2032.
- Some of the managers' stakes can be paid for in shares, so not all of the $790M is due in cash.

## Sources

SEC EDGAR, CIK 883237 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0000883237-26-000064; 10-Q (October mandate, Keystone, loans): 0000883237-26-000065
- 10-K for 2025 (assets by manager): 0000883237-26-000009
