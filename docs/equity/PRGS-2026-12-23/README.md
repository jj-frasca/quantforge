# Progress Software (PRGS): 2026-12-23

**View: wait for the 19 January results.** The shares fell 22 % on 18 December, to $29.16, after a revenue
shortfall. At $29.52 (close of 2026-12-21) the base case returns about 14.1 % a year for three years, against an
assumed 8 % for the index. But the company owes more than its shares are worth. If the shortfall is the start
of a slow decline, the return is about −8 % a year. In the bear case the shares are worth nothing.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Progress buys mature business software companies and runs them for cash. Fiscal years end in November.

| | FY2023 | FY2024 | FY2025 | FY2026, preliminary |
|---|---|---|---|---|
| Revenue, $M | 694 | 753 | 978 | 1,035 |
| Owner earnings after interest, $M (operating cash − capital spending − stock pay) | 128 | 160 | 165 | 195 |
| Owner earnings after interest, % of revenue | 18.4 | 21.2 | 16.8 | 18.8 |

- **What went wrong.** Fourth-quarter revenue was about $288M, against guidance of $297M to $305M. Management blames
  deals that slipped into the next year, fewer deals closed, and exchange rates.
- **What held up.** Cash from operations was about $290M, above guidance. Recurring revenue without the new
  purchase grew about 1 %.
- **There is little growth without purchases.** Customers kept 99 % of their spending, or 98 % with Domo. Sales have
  grown since FY2023 mainly because the company spent about $1.3B on ShareFile, Domo and a smaller deal.
- **Debt is large.** I estimate $1.63B: $450M of 3.5 % notes due 2030, and about $1.18B of floating-rate bank debt
  after borrowing $390M for Domo in September. The equity is worth $1.24B at this price.
- **A data-breach case is open and uninsured.** Hackers used the company's MOVEit product to take customers'
  data in 2023. Plaintiffs asked for class certification in August 2026. The court dismissed 23 of 33 test claims, in
  whole or part. The $15M of insurance is used up, no loss is reserved, and the company says it cannot estimate one.
- **Leadership is changing.** A new chief executive started on 1 December, and the head of the largest product
  group is retiring.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −6 % | 0 % | +3 % |
| Final owner-earnings margin before interest (22 % today, normalised) | 17 % | 22 % | 25 % |
| Exit multiple of owner earnings | 7 | 9.9 | 12 |
| Claims, $M | 300 | 50 | 25 |
| Value per share in 2029 | $0 | $44 | $81 |
| **Return a year from $29.52** | **total loss** | **+14.1 %** | **+39.9 %** |
| Highest price today that earns 10 % a year | $0 | $33 | $61 |

**The trend most likely to break the base case** is a slow decline in revenue, 3 % a year, with the margin at 21 %:

| Slow decline | Return a year | Price that earns 10 % |
|---|---|---|
| Exit multiple falls to 8 | −8.3 % | $17 |
| Exit multiple stays at 9.9 | +4.5 % | $25 |

These two cases are in `inputs-decline.json`, written before either file was run.

- **Starting revenue** is $1,265M: FY2026 without Domo, about $980M, plus the $285M a year that management expects
  Domo to settle at.
- **Normalised margin.** Management's 36–37 % target margin for FY2027, less stock pay, regular deal and restructuring
  costs, and tax, gives about 21 %. FY2026 cash before interest gives about 25 %. I used 22 %.
- **Base multiple** is the company's own today, after debt and cash.
- **Claims** are guesses at the breach case. Nothing in the filings supports a number.

## What would change the view

**It becomes attractive if** the January report shows that the late deals closed, recurring revenue without Domo is
still at least flat, and FY2027 guidance is consistent with revenue near $1.26B.

**The base case is broken if** any of these happens:
- recurring revenue without Domo falls on the year;
- net retention drops below 97 %;
- a class is certified in the breach case, or a settlement above about $100M is announced;
- the company makes another large purchase before net debt falls below three times its cash earnings.

**Next review:** 19 January 2027, the full fourth-quarter report.

## Limits

- The FY2026 figures are unaudited estimates by management. The November balance sheet is not published, so the
  debt and cash are my estimates from August's figures and the Domo loan.
- The breach case could cost far more or far less than I assume, and it matters most when the equity is thin.
- The model keeps interest constant. [The 30 December check](../../findings/FINDING-609-progress-debt-payments.md)
  puts the earlier rough $1 estimate in context. Even assigning all interest to bank debt at a uniform rate,
  annual repayments add about $0.85 per share at exit. The published cases give no credit for this.
- The company was chosen because it scored well in the fundamentals pool outside the sealed cohorts and had
  just fallen. A fresh fall is not evidence of a bargain. Growth, margins and multiples are my judgement.
- The price is a Yahoo close. The company pays no dividend, and the module models no buybacks.

## Second check

I checked this page against the December preliminary results again on 2026-12-24. The figures match, and no input changed.

- **Two risks can add up.** If bank rates rise by two points, the base case returns about 13 % a year, not 14.1 %. If the breach case costs
  $300M, it returns 8.7 %. With both it returns 7.4 %.
- The assumed margin of 22 % is below the five-year average of 24.0 % ([FINDING-416](../../findings/FINDING-416-margins-return-to-average.md)). The margin is not the weak point. Sales
  and debt are.
- **The debt falls due soon after the forecast ends:** $450M of notes on March 1, 2030 and about $1.18B of bank debt in July 2030 ([FINDING-419](../../findings/FINDING-419-debt-due-inside-the-forecast.md)). Whoever buys at the end of the forecast buys
  a company that must borrow again, at a price that depends on whether revenue has recovered.
- **One clause can bring the bank debt forward to about November 30, 2029.** It applies if the notes are still there and Progress has less than $600M of cash and unused credit. On today's earnings it would have
  about $1.1B, so I do not expect it. In a slow decline it matters more.

**Added 2026-12-30: how to read the January forecast.** In the four years since 2014 without a purchase, sales ended 2.5 % below the middle of the first forecast in the median year, while cash always reached its range
([FINDING-619](../../findings/FINDING-619-progress-misses-sales-not-cash.md)). So use the low end of the 2027 sales range and the middle of the cash range. No input changed.

## Sources

SEC EDGAR, CIK 876167 (`facts.json` holds annual figures with accession numbers):
- Preliminary results, 2026-12-17: 0000876167-26-000145
- Chief executive change, 2026-11-30: 0001552781-26-000571
- 10-Q for the quarter to 2026-08-31: 0000876167-26-000111; results and slides: 0000876167-26-000110
- Domo purchase completed, 2026-09-22: 0001552781-26-000497
