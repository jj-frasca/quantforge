# Amdocs (DOX): 2026-12-23

**View: watch; the market has priced in the loss of most T-Mobile work, and little else going wrong.** At $46.62 (close of 2026-12-23) the base case returns about 9 % a year for three years, against an assumed 8 % for the index. If AI also shrinks its other contracts, holders lose 3 % to
15 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Amdocs writes and runs the billing and customer systems of phone companies. AT&T brings in 27 % of sales and T-Mobile 18.5 %.

| Year to September | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|
| Revenue, $M | 5,005 | 4,533 | 4,697 |
| Operating profit, $M | 629 | 732 | 683 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 514 | 540 | 457 |
| Shares bought back, $M | 563 | 551 | 511 |

- **It is in a dispute with T-Mobile.** Each side says the other broke their contracts, and each threatens to end them or go to arbitration. The company disclosed this on November 3, 2026, and the shares fell 30 % the next day, from $62.43 to $43.66.
- **The forecast is poor.** Revenue falls 14 % to 18 % in the year to September 2027. About half of that is the sale of its media business and the end of hardware resale. Adjusted profit per share falls 26 % to 30 %, and free cash flow is $440M to $500M.
- **The forecast already assumes most T-Mobile work goes.** The chief executive expects other customers to grow by mid-single digits. On my arithmetic, that leaves about $300M of T-Mobile revenue, against $870M last year.
- **It signed an eight-year deal with AT&T,** and expects sales to grow by mid-single digits again in the following year.
- **Restructuring has become a habit.** It has cost $71M to $153M in each of the last four years.
- **It spends more than it earns on buying shares and companies.** After the year ended it borrowed $500M and paid $340M for an insurance software company.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −9 % | −3 % | 0 % |
| Final owner-earnings margin (11 % today) | 8 % | 12 % | 14 % |
| Exit multiple of owner earnings | 7 | 11.5 | 13 |
| Value per share | $17 | $60 | $88 |
| **Return a year from $46.62** | **−28.0 %** | **+8.7 %** | **+23.5 %** |
| Highest price today that earns 10 % a year | $13 | $45 | $66 |

**The trend most likely to break the base case** is AI. After T-Mobile, other phone companies sign smaller contracts because they need fewer outside staff to run their systems. Revenue falls 6 % a year and the margin drops to 9.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Contracts shrink, exit multiple 8 | −15.0 % | $22 |
| Contracts shrink, exit multiple 11.5 | −4.1 % | $31 |
| Base business, exit multiple 8 | −3.0 % | $32 |

They are in `inputs-ai.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 52 % of companies with similar margins did as well as this base case over three years, and 33 % did as badly as the
stress case. The base case is about an even bet.

- **Starting margin** of 11 % is about $517M before interest and after stock pay. Last year's cash flow, after restructuring, and the forecast for next year both give roughly that share of sales.
- **Base growth** of −3 % a year is one fall of 16 % followed by two years of growth near 4 %.
- **Base multiple** is 11.5, the company's own multiple today.
- **Cash and debt** include what happened after September: the $500M loans, the $340M purchase, the $68M media sale and the repayment of $300M of short-term debt. I assumed that repayment.
- **Claims** of $100M cover the unfunded part of severance owed to staff in Israel and the share of subsidiaries that others own.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $32, or T-Mobile and Amdocs settle and the contracts continue.

**The base case is broken if** any of these happens:
- an arbitrator orders Amdocs to pay T-Mobile large damages;
- the forecast for the year to September 2027 is cut again;
- twelve-month backlog, $3.5B in September, falls further in either of the next two quarters;
- AT&T reduces its contract.

**Next review:** first-quarter results in early February 2027.

## Limits

- No amount has been claimed in the dispute, and the cases do not include a payment by either side.
- The forecast can change if T-Mobile leaves sooner than the company expects.
- Amdocs files foreign-company forms, so `facts.json` has yearly figures only.
- One point of margin changes the value by about $5.50 a share.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

[Report on the T-Mobile dispute](https://www.fierce-network.com/broadband/amdocs-reveals-dispute-t-mobile-causing-it-major-headwinds).

SEC EDGAR, CIK 1062579 (`facts.json` holds annual figures with accession numbers):
- Results for the year to 2026-09-30 and forecast: 0001193125-26-445966
- 20-F (customers, dispute, awards, loans): 0001193125-26-491009
