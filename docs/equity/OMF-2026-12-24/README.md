# OneMain (OMF): 2026-12-24

**View: follow closely; a well-run lender to risky borrowers at 8 times earnings.** At $54.91 (2026-12-24) the base case returns about 16.2 % a year for three years, against an assumed 8 % for the index.
If a recession raises loan losses, the loss is 11 % to 17 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

OneMain lends to Americans with weak credit, through about 1,300 branches and online. Its loans yield 22.6 %. It also offers car loans and credit cards.

| | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|
| Net interest income, $M | 3,808 | 4,183 | 4,395 |
| Loans written off, net, $M | 1,846 | 1,837 | 1,978 |
| Running costs, $M | 1,607 | 1,707 | 1,801 |
| Net income, $M | 509 | 783 | 767 |

- **Late payments are falling.** Loans 30 or more days late were 5.34 % in September, against 5.55 % a year before.
- **Losses are at the high end of its forecast.** It now expects to write off close to 7.9 % of loans in 2026. It expects less in 2027, near 7 % for loans other than credit cards.
- **Profit fell last quarter because lending grew.** Net income was $185M, against $199M. It must set aside money for losses on the day it makes a loan, and new loans rose 17 %.
- **It pays holders well:** $4.20 a share in dividends, or 7.6 % of the price, plus buybacks.
- **It can now open a bank.** Two regulators approved it in November, with conditions. Deposits could cost less than its bonds.

## The main danger is debt

- **It owes $24.4 billion against $3.4 billion of equity.** Of that equity, $1.75 billion is goodwill and similar assets.
- **Small changes in losses matter.** One extra point of write-offs costs about $195M a year after tax, or a quarter of net income.
- **Funding is spread out.** It has $7.5 billion of unused credit lines and $12.3 billion of loans not pledged to anyone.
- **Unemployment was 4.0 % in November,** so today's losses come from a good job market, not a weak one.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of income after funding costs, a year | +1 % | +6 % | +8 % |
| Net income as a share of it (14.7 % today) | 7.5 % | 15.5 % | 17.5 % |
| Price ÷ net income at the end | 6 | 8 | 10 |
| Capital tied up, $M | 300 | 400 | 500 |
| Value per share | $32 | $86 | $121 |
| **Return a year from $54.91** | **−16.5 %** | **+16.2 %** | **+30.2 %** |
| Highest price today that earns 10 % a year | $24 | $65 | $91 |

**The trend most likely to break the base case** is a recession that raises loan losses:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Heavy loan losses, exit multiple 6 | −16.5 % | $24 |
| Heavy loan losses, exit multiple 8 | −10.6 % | $30 |
| Base business, exit multiple 6 | +8.2 % | $52 |

They are in `inputs-credit.json`, written before either file was run.

- **Income after funding costs** is net interest income plus insurance and other income: $5,204M in 12 months.
- **Base margin** of 15.5 % is slightly above today's. It assumes write-offs near 7 %, as management expects.
- **Heavy losses** means write-offs about 2 points higher, near 9.5 %, plus $400M for reserves.
- **Exit multiple:** the shares ended the last eight years at 5 to 12 times earnings.
- **Shares** are 115.5M, including staff awards.
- **Few similar companies did as well as the base case.** It needs yearly owner earnings to reach 1.3 times today's figure in three years. In the past, 34 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).

## Compared with Sallie Mae

| | OneMain | [Sallie Mae](../SLM-2026-12-24/README.md) |
|---|---|---|
| Price ÷ net income | 8.3 (last 12 months) | 7.7 (2026 forecast) |
| Loans written off, yearly rate last quarter | 6.9 % | 2.3 % |
| Trend in late payments | better | slightly worse |
| Last quarter's net income | $185M | loss of $32M |
| Base return a year | +16.2 % | +19.9 % |
| Loss in the credit stress | −17 % to −11 % | −13 % to −6 % |

## What would change the view

**It becomes attractive if** the price is near $45, where a multiple of 6 leaves room for error. It also does if write-offs fall below 7 % for a full year.

**The base case is broken if** any of these happens:
- loans 30 or more days late rise from a year before for two quarters;
- write-offs pass 8.5 % for a full year;
- a law caps loan rates near its 22.6 % yield.

**Next review:** February 2027, with full-year results and the 2027 forecast.

## Limits

- **A deep recession could be far worse than my stress case.** I did not test one like 2008, when the company had another owner and other loans.
- Its newer card and car loans have not been through a recession.
- Profit depends on how much it sets aside for future losses, which is a judgement. Reserves are 11.7 % of loans.

## Sources

SEC EDGAR, CIK 1584207 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001584207-26-000038; 10-Q: 0001584207-26-000041; 10-K: 0001584207-26-000008
- Bank approval, 2026-11-17: 0001584207-26-000044
- Results call, 2026-10-30 (transcript, stockanalysis.com)
- FRED: unemployment rate (UNRATE). Share prices: Yahoo closes

**A recession like 2008, added 2026-12-30:** write-offs on such loans rose by 4.2 points at the peak then, not by the 2 points assumed above. With those losses holders would lose about 17 % to 23 % a year, and one year would bring no profit. See [FINDING-638](../../findings/FINDING-638-onemain-with-the-losses-of-2009.md).

## Second check

**Interest rates are still rising.** I should have checked this before the first version. The Federal Reserve raised its rate on 9 December to between 4 % and 4.25 %, the second rise since September. Its own projection is 4.6 % for the end of 2027.

OneMain pays about 5.8 % on its debt now. In August it borrowed at 5.15 % for a two-year bond backed by loans, before the last two rises. Its old debt is replaced over several years, so higher rates reach profit slowly.

If its average cost rose by half a point, profit would fall by about $90M a year after tax, or 12 %. It could charge new borrowers more, but it already charges 22.6 %.

Sources: Federal Reserve statement of 2026-12-09; results call of 2026-10-30; FRED (DFEDTARU). No input changed.
