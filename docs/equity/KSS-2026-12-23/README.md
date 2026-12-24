# Kohl's (KSS): 2026-12-23

**View: watch; profit this year is flattered by one-off gains, and the shares have doubled from their low.** At $22.70 (close of 2026-12-23) the base case returns about 11 % a year for three years, against an assumed 8 % for the index. It only needs sales to stay flat. If shopper numbers fall
again, the shares return between −14 % and −7 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Kohl's runs more than 1,100 department stores in the United States.

| Year to January | 2024 | 2025 | 2026 | 12 months to October 2026 |
|---|---|---|---|---|
| Revenue, $M | 17,476 | 16,221 | 15,527 | 15,493 |
| Operating profit, $M | 717 | 433 | 624 | 736 |
| Operating cash − capital spending − stock pay, $M | 549 | 152 | 974 | 859 |

- **Sales grew last quarter.** Comparable sales rose 1.2 %, after four years of falling yearly sales. The company expects the holiday quarter to be flat to 2 % higher.
- **Much of this year's profit will not repeat.** Of the $4.30 to $4.50 a share it forecasts, $2.60 comes from tariff refunds, a tax settlement and property sales.
- **The underlying margin is about 3.4 %** before interest and tax: the forecast of 4.7 % to 4.9 %, less 1.4 points for refunds and property sales.
- **It received about $190M of tariff refunds.** Those are in the cash figures above.
- **Rent-like debts are large.** Long leases and property loans total $2.3B, on top of $1.3B of bonds. Interest and repayments on the leases and property loans take roughly $250M a year.
- **Bonds are being bought back below face value:** $113M this year for $98M. One bond, $360M due in 2030, costs 10 % a year.
- **The chief merchant was replaced in September 2026.**

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | −0.5 % | +1.5 % |
| Final owner-earnings margin (3.2 % today) | 1.2 % | 3 % | 4 % |
| Exit multiple of owner earnings | 4 | 6.5 | 8 |
| Value per share | $6 | $31 | $53 |
| **Return a year from $22.70** | **−37.5 %** | **+10.9 %** | **+33.0 %** |
| Highest price today that earns 10 % a year | $4 | $23 | $40 |

**The trend most likely to break the base case** is shopper numbers. This year's small growth does not last, and part of the gain from lower costs goes with it. Revenue falls 2.5 % a year and the margin drops to 2 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Shoppers leave again, exit multiple 5 | −13.8 % | $11 |
| Shoppers leave again, exit multiple 6.5 | −7.0 % | $14 |
| Base business, exit multiple 5 | +3.2 % | $19 |

They are in `inputs-traffic.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 58 % of companies with similar margins did as well as this base case over three years, and 31 % did as badly as the
stress case. The base case is not demanding by that measure. But Kohl's own sales fell about 5 % a year from January 2022 to January 2026, so flat sales would be a real change.

- **Starting margin** of 3.2 % is about $500M: underlying profit, less interest and repayments on leases and property loans, less tax, plus $320M by which depreciation exceeds spending on stores.
- **That last part cannot last for ever.** Without it, owner earnings would be under half as much. Stores need money in the end.
- **Base multiple** is 6.5, the company's own multiple today.
- **Leases and property loans** are treated as rent: their cost is in owner earnings and they are not in debt.
- **Shares** are 115M: 111M in November plus an allowance for unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $19, or comparable sales grow for four quarters in a row with an underlying margin above 3.5 %.

**The base case is broken if** any of these happens:
- comparable sales fall in the holiday quarter;
- the forecast for the next year shows an underlying operating margin below 3 %;
- credit-card income falls more than 10 % from a year earlier;
- spending on stores has to rise above $500M a year.

**Next review:** holiday-quarter results in March 2027.

## Limits

- One point of margin changes the value by about $11 a share, and the margin is thin.
- The land and buildings Kohl's owns could be worth more than these values suggest. No case includes a sale.
- October cash is before the holiday season, when suppliers are still owed money.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

Added 2026-12-24. No input changed.

- **$323M of its supplier bills sit in a programme that lets a bank pay the supplier early,** up from $255M a year ago. If all of it counts as debt, the base case returns 7.4 % a year, not
  10.9 % ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)).
- **The page left out $178M of disputed tax,** the total of tax positions that the company says may not hold (annual report, January 2026). It may never have to pay. If it pays all of it, the base case returns 9.0 % a year, not 10.9 % ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)). With those supplier bills counted too, it returns 5.4 %.

## Sources

SEC EDGAR, CIK 885639 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-10-31 and forecast: 0001193125-26-473133
- 10-Q (bonds, leases, refunds, shares): 0001193125-26-486968
- New chief merchant: 0001193125-26-377068
- 10-K for the year to 2026-01-31: 0001193125-26-115982
- 10-K for the year to 2026-01-31 (disputed tax): 0001193125-26-115982
