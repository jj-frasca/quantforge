# Graco (GGG): 2026-12-23

**View: a very good company, not cheap enough yet.** At $69.95 (close of 2026-12-21) the base case returns about 10.8 % a year for three years,
against an assumed 8 % for the index. That needs 5 % growth and investors who keep paying 20 times owner earnings. If growth stays near the
2 % average since 2022 and the multiple falls to 16, the return is about −3 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Graco makes paint sprayers for contractors, and pumps and dispensers for factories.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 2,196 | 2,113 | 2,237 | 2,310 |
| Owner earnings, $M (operating cash − after-tax interest income − capital spending − stock pay) | 422 | 469 | 588 | 551 |
| Owner earnings, % of revenue | 19.2 | 22.2 | 26.3 | 23.8 |

- **Few companies keep this much of each sale.** Capital spending also fell from $185M in 2023 to $60M once new factories were finished.
- **Growth has been slow.** Revenue rose about 2 % a year from 2022 to 2025. Last quarter it grew 4 % without purchases.
- **Profit is flat.** Adjusted operating profit rose 1 % last quarter on 8 % more revenue. Product costs rose faster than prices.
- **Tariff refunds helped.** It received $9M this year, net of related charges. I leave them out.
- **It has just swapped cash for debt.** It paid $462M in August for Valco Melton, which makes glue-dispensing machines, and $600M in November for
  a rapid buyback of about 5 % of its shares. It had $624M of cash and almost no debt a year ago. It now owes about $600M net.
- **It paid a full price for Valco:** about 14 times 2025 profit before interest, tax and depreciation.
- **Demand is mixed.** Sales to professional painters grew. Sales in Europe fell in one small division, while Asian chip-equipment demand rose.
- **The finance chief is new.** Sanjiv Gupta, from General Motors, started in April 2026.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −1 % | +5 % | +7.5 % |
| Final owner-earnings margin before interest (23 % today) | 19 % | 23.5 % | 25 % |
| Exit multiple of owner earnings | 14 | 20.4 | 21 |
| Value per share in 2029, including all cash earned until then | $45.60 | $95.10 | $111.60 |
| **Return a year from $69.95** | **−13.3 %** | **+10.8 %** | **+16.8 %** |
| Highest price today that earns 10 % a year | $34.30 | $71.50 | $83.80 |

**The trend most likely to break the base case** is that growth stays slow and investors stop paying extra for quality. Sales then grow 2 % a year
and the margin slips to 21.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Slow growth, exit multiple 16 | −3.0 % | $48.00 |
| Slow growth, exit multiple 20.4 | +4.4 % | $59.90 |
| Base business, exit multiple 16 | +2.9 % | $57.30 |

They are in `inputs-premium.json`, written before either file was run.

- **Starting revenue** of $2,430M is nine months of sales plus the middle of the fourth-quarter forecast, plus eight months of Valco.
- **Starting margin** of 23 % is the last year's cash without refunds, a little lower because Valco earns less.
- **Debt** is September's $134M plus the $600M buyback.
- **Shares** are 154.4M: October's 160.4M less about 8.5M from the buyback, plus 2.5M for stock options. The final count comes in March.
- **Base multiple** is the company's own today, after debt and cash.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** sales grow at least 5 % without purchases for two quarters and profit grows at least as
fast. A price near $57 would also do it, since the base business then earns 10 % even at a multiple of 16.

**The base case is broken if** any of these happens:
- sales without purchases fall for two quarters;
- operating margin falls below 25 % for a full year;
- it makes another large purchase with borrowed money;
- Valco still loses money at the end of 2027.

**Next review:** early February 2027, with fourth-quarter results, then March for the final buyback count.

## Limits

- One point of margin changes the 2029 value by about $4 a share. The multiple matters far more.
- I have no evidence that 20 is the right multiple for a company growing 5 % a year.
- The buyback price and the share count are estimates until March.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked this page against the September report, the 2025 annual report and the November filings on 2026-12-24. The figures match, and
no input changed. Three points make the base case look too hopeful:

- **Capital spending is too low.** I counted $60M, the last twelve months. The company expects about $80M in 2026, and depreciation of
  buildings and machines was $77M in 2025. With $80M, the base case returns about 9.4 % a year, not 10.8 %.
- **The margin is far above its past.** Owner earnings before interest averaged about 19 % of revenue over five years. If the margin ends
  halfway back, the base case returns 6.3 % ([FINDING-416](../../findings/FINDING-416-margins-return-to-average.md)).
- **Smaller stocks added $55M to 2025's cash.** That cannot be repeated every year.

The 6.3 % is too harsh, though. Graco built factories in 2021 to 2023, and built up stock and then ran it down. If I set capital spending at $80M
in all five years and take out every rise and fall in stock, the average is 21.6 %, and 2025 falls from 27.1 % to 23.1 %. Ending halfway
between those two, with $80M of capital spending, the base case returns about 9 % a year. It still misses 10 %. This leaves out customer and
supplier balances, and a growing company needs some extra stock.

Graco also raised its credit line from $750M to $1.25B in November, and bought another small business after September.

## Sources

SEC EDGAR, CIK 42888 (`facts.json` holds annual figures with accession numbers):
- 10-Q for the quarter to 2026-09-25: 0000042888-26-000145
- Buyback: 0001193125-26-455736; Valco Melton purchase: 0001193125-26-377613
- 10-K for 2025: 0000042888-26-000081
