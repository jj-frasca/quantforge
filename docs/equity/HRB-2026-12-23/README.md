# H&R Block (HRB): 2026-12-23

**View: watch closely, and wait for the spring tax season.** At $48.37 (close of 2026-12-21) the base case returns about
14.1 % a year for three years, against an assumed 8 % for the index. It assumes that clients keep accepting price rises of
about 4 % a year. The number of clients has not grown for four years. If price rises stop, the return is about −2.1 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

H&R Block prepares tax returns in about 8,600 offices and sells tax software. Fiscal years end in June.

| | FY2024 | FY2025 | FY2026 |
|---|---|---|---|
| Revenue, $M | 3,610 | 3,761 | 3,945 |
| Owner earnings before interest, $M | 610 | 564 | 706 |
| Owner earnings before interest, % of revenue | 16.9 | 15.0 | 17.9 |
| US returns prepared by its staff and franchisees, change | −1.3 % | −0.9 % | −0.1 % |
| Paid online returns, millions | 3.8 | 3.8 | 3.6 |

Owner earnings are operating cash, less interest income and interest paid after tax, less capital spending, less purchases of
franchises and other firms, less stock pay. I count the purchases because they help hold up the client numbers.

- **Growth is price.** In FY2026 the average charge rose 4.0 % at its own offices and 4.2 % online, while total assisted returns
  fell 0.1 %. Assisted returns also fell 3.2 % in FY2023. The trend is improving, but it is not growth.
- **Reported profit flatters FY2026.** An old IRS case closed and added $84M to net income once. My figures use cash.
- **A September balance sheet hides the borrowing.** The company loses money until February and borrowed $945M on its credit line
  by December 2025. I use June figures for debt and cash, and count earnings from July 2026.
- **It returns nearly all its cash.** FY2026 paid out $211M in dividends and $513M in buybacks. A new $1.5B plan assumes $500M
  of buybacks a year.
- **Management is confident.** On 3 December it forecast revenue growth of 4 % to 6 % a year and about two more points of profit
  margin by FY2029. Free cash flow would approach $900M, against $756M in FY2026.
- **AI is the open question.** The company names it as a competitive risk and offers its own tools. Paid online
  returns, the easiest to replace, fell in FY2026.

## Three cases to mid-2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +4 % | +5.5 % |
| Final owner-earnings margin before interest (18 % today) | 13 % | 18 % | 20 % |
| Exit multiple of owner earnings | 6 | 9.4 | 11 |
| Claims, $M | 150 | 100 | 50 |
| Value per share | $28 | $72 | $96 |
| **Return a year from $48.37** | **−16.9 %** | **+14.1 %** | **+25.7 %** |
| Highest price today that earns 10 % a year | $21 | $54 | $72 |

**The trend most likely to break the base case** is that clients stop accepting higher prices. Growth is then 1 % and the
margin 16 %. The other rows change one or two things:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Price rises stop, exit multiple 7 | −2.1 % | $34 |
| Price rises stop, exit multiple 9.4 | +6.3 % | $44 |
| Base business, exit multiple 7 | +5.2 % | $42 |
| Base growth, margin back to the three-year average of 16.6 % | +10.7 % | $49 |
| Starts at that average, price rises stop, exit multiple 8 | −1.0 % | $35 |

The first three rows are in `inputs-pricing.json`, written before any file was run. The last two are in
`inputs-average-margin.json`. I added them afterwards, when the cash-flow statement showed that FY2026 was better than usual.

- **Margin.** FY2026 cash gives 17.9 %. Management's FY2027 profit forecast, less full tax, capital spending and purchases,
  gives about 18 %.
- **Base multiple** is the company's own today, after debt and cash.
- **Claims** are for unsettled tax positions of $136M. The base case assumes that most of them are lost.
- **Shares** are 123M: October's count plus my allowance for unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the results in May 2027 show assisted returns flat or higher, an average charge up at least 3 %,
and paid online returns no longer falling. A price near $44 would also do it, since the weaker business then earns 10 % if the
multiple holds.

**The base case is broken if** any of these happens:
- total assisted returns fall more than 1 % in the 2027 season;
- the average charge rises less than 2 %;
- paid online returns fall more than 5 % again;
- the government or a large AI provider offers free filing that covers most simple returns.

**Next review:** February 2027 for early-season results, then May 2027 for the full season.

## Limits

- A client count that is stable today says little about what AI does in three years. This is the main risk, and I cannot measure it.
- Earnings from July 2026 are counted, but the return runs for three full years from December. That understates it slightly.
- The company is defending several lawsuits, some about its online products and free filing. No loss range is given for them.
- The share count stays flat, although the company buys back stock. The model counts that cash at face value.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked this page against the annual report, the September report and the December forecast on 2026-12-24. The figures match, but the
page mixes two dates. Cash and debt are from June, while the share count is from October.

- From July to September the company spent $117M on its own shares and $53M on dividends. That $170M is still counted as cash.
- Without it, the base case returns about 13.4 % a year, not 14.1 %. If price rises stop, the return is about −3.1 %, not −2.1 %.
- The five-year average margin is 20 %, or about 19 % after buying franchises, which that average leaves out. The assumed 18 % is
  below both, so the base case does not need an unusually good year
  ([FINDING-416](../../findings/FINDING-416-margins-return-to-average.md)).

**Added 2026-12-28: clients have been going to other preparers.** Its assisted returns trailed the whole professional market in all ten
normal seasons since 2014, by about 2.8 points in a typical one and 0.4 points in 2026 ([FINDING-512](../../findings/FINDING-512-hr-block-has-lost-ground-every-season.md)). Price rises more than covered it.
At 2 % sales growth, with nothing else changed, the base case returns about 11.1 % a year. No input changed. In May 2027, a gap of 2.5 points or more would mean that 2026 was an exception.

**Added 2026-12-30: price rises have cost clients, and still paid.** In ten seasons, one more point of price went with about 0.4 points fewer clients against the market. Charge and clients
together grew 0.8 % a year over all ten, 2.8 % from 2023 to 2026, and about 4 % in the last two. So the 4 % here needs those two to repeat. Two points less margin would
hurt more than three points less growth ([FINDING-612](../../findings/FINDING-612-hr-block-prices-and-clients.md)). No input changed.

## Sources

SEC EDGAR, CIK 12659 (`facts.json` holds annual figures with accession numbers):
- Three-year plan, 2026-12-03: 0000012659-26-000049
- 10-Q for the quarter to 2026-09-30: 0000012659-26-000036; results: 0000012659-26-000035
- 10-K for FY2026: 0000012659-26-000026; FY2025: 0001605297-25-000016; FY2024: 0001838862-24-000030; FY2023:
  0001838862-23-000027
