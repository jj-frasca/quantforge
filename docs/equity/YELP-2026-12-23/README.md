# Yelp (YELP): 2026-12-23

**View: cheap, but its main business is shrinking; watch.** At $17.76 (close of 2026-12-23) the base case returns about 11 % a year for three years, against an assumed 8 % for the index. That already
assumes advertising falls 5 % a year. If it falls 9 % a year, the loss is about 9 % to 18 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Yelp sells advertising to local businesses such as plumbers and restaurants. Advertising was 91 % of third-quarter revenue.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,337 | 1,412 | 1,465 | 1,468 |
| Operating profit, $M | 79 | 151 | 185 | 169 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 106 | 90 | 190 | 155 |

- **Advertising is falling.** It fell 6 % in the third quarter. Restaurants and shops fell 13 %, home and local services 2 %. Ad clicks fell 8 %.
- **Fewer people visit.** In 2025 visits from desktops fell 6 %, from phone browsers 7 % and from the app 2 %. The company says AI answers in search engines may be hurting its traffic.
- **Other revenue is growing.** It rose 82 % to $34M in the quarter, partly because Yelp bought Hatch, which makes AI tools for handling customer enquiries. It also sells data to OpenAI and Meta.
  The target is $250M a year by the end of 2028.
- **Stock pay is falling.** It was 6 % of revenue in the quarter, down from 9 % a year earlier. This is a real gain for shareholders.
- **The cash pile has been spent.** Hatch cost about $271M and buybacks $200M in nine months. Buybacks averaged $26.14 a share in the third quarter and are now paused to repay a loan.
- **It is cutting nearly 5 % of its staff.** The charge is $14M to $16M, and most of the savings will be spent again.
- **It is suing Google** over local search. The trial is set for September 2028. My cases count nothing for it.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −6 % | −2 % | +2 % |
| Final owner-earnings margin (8 % today) | 3 % | 8.5 % | 11 % |
| Exit multiple of owner earnings | 5 | 7.8 | 10 |
| Value per share | $8 | $24 | $40 |
| **Return a year from $17.76** | **−22.6 %** | **+10.6 %** | **+31.0 %** |
| Highest price today that earns 10 % a year | $6.18 | $18.07 | $30 |

**The trend most likely to break the base case** is that people ask AI assistants instead of Yelp. Advertising then falls about 9 % a year and the margin drops to 4.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Advertising falls faster, exit multiple 4 | −18.2 % | $7.32 |
| Advertising falls faster, exit multiple 7.8 | −8.7 % | $10.16 |
| Base business, exit multiple 4 | −3.0 % | $12.18 |

They are in `inputs-ads.json`, written before either file was run.

- **Starting margin** of 8 % is about $117M, below the $155M of the last year. Recent cash taxes were unusually low, and I charge a normal amount.
- **Starting revenue** of $1,457M is within the company's 2026 forecast of $1,455M to $1,460M.
- **Cash** of $100M is my estimate for December, after taking off the loan. September's figures were $120M of cash and a $75M loan, cut to $50M by 30 October.
- **Base multiple** is the company's own today, after cash.
- **Shares** are 56.5M: September's 54.5M plus an allowance for awards. All existing options cost far more than today's price to use, on average.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** advertising falls by less than 3 % for two quarters while other revenue keeps growing, or the price falls to about $12. At that price the
base business earns 10 % a year at a multiple of 4.

**The base case is broken if** any of these happens:
- advertising falls by more than 8 % in two quarters running;
- services advertising falls as fast as restaurant advertising;
- other revenue is below $40M a quarter at the end of 2027;
- it makes another purchase as large as Hatch.

**Next review:** February 2027, with fourth-quarter results and the 2027 forecast.

## Limits

- One point of margin changes the value by about $2.40 a share.
- Up to $30M of payments to Hatch staff fall due over two to three years. They are in reported costs, but I did not model their timing.
- The filings do not say how much revenue comes from OpenAI or Meta, or when those contracts end.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

Added 2026-12-24. No input changed.

- **The page left out $81M of disputed tax,** the total of tax positions that the company says may not hold (annual report, December 2025). It may never have to pay. If it pays all of it, the base case returns 8.4 % a year, not 10.6 % ([FINDING-418](../../findings/FINDING-418-supplier-finance.md)).

## Sources

SEC EDGAR, CIK 1345016 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001345016-26-000072; 10-Q: 0001345016-26-000075
- 10-K for 2025 (visits, search risk): 0001345016-26-000019
- Job cuts, 2026-11-18: 0001345016-26-000077
- 10-K for 2025 (disputed tax): 0001345016-26-000019
