# SEI Investments (SEIC): 2026-12-23

**View: watch closely; a strong business that is growing fast, at a fair price.** At $100.14 (close of 2026-12-23) the base case returns about 12 % a year for three years, against an assumed 8 % for the index. If markets fall and stay low, the shares return between −6 % and +4 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

SEI keeps the books for investment funds, runs software for private banks, and manages money for advisers and institutions. It also owns 38.4 % of LSV, a fund manager.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,920 | 2,125 | 2,297 | 2,534 |
| Operating profit, $M | 425 | 552 | 627 | 746 |
| Operating cash − capital spending and software, $M | 388 | 566 | 555 | 641 |

- **Growth is broad.** Revenue rose 14 % last quarter. About 4 points came from buying control of Stratos, a network of financial advisers.
- **Margins are widening.** The private-bank business made 20 % on revenue, up from 16 %. New sales in nine months already beat the record for any full year.
- **LSV is a risk.** It brought in $111M of the $699M of pre-tax profit in nine months. Clients took out $5.3B last quarter.
- **It paid $32.5M to walk away** from buying the Mexican part of Stratos. That was a one-time cost.
- **It still has to buy the rest of Stratos.** Other owners hold 42.5 % and can sell it to SEI in stages from late 2028.
- **It has $400M of cash and little debt.** It spent $536M on its own shares in nine months.
- **People:** the head of asset management was dismissed on December 7, after about two years. A day later the board gave six leaders extra share awards to keep them.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +7 % | +10 % |
| Final owner-earnings margin (26 % today) | 21 % | 27 % | 29 % |
| Exit multiple of owner earnings | 11 | 17 | 20 |
| Value per share | $60 | $141 | $189 |
| **Return a year from $100.14** | **−15.6 %** | **+12.2 %** | **+23.5 %** |
| Highest price today that earns 10 % a year | $45 | $106 | $142 |

**The trend most likely to break the base case** is a long fall in share prices, because many fees depend on the value of assets. Revenue grows 1 % a year and the margin slips to 23 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Markets fall, exit multiple 13 | −6.1 % | $62 |
| Markets fall, exit multiple 17 | +1.0 % | $78 |
| Base business, exit multiple 13 | +4.1 % | $85 |

They are in `inputs-markets.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 36 % of companies with similar margins did as well as this base case over three years, and 36 % did as badly as the stress case. For the base case: record sales have not all turned into revenue yet. Against it: markets have been strong, and that lifts fees.

- **Starting revenue** of $2,650M is last quarter's rate for a year.
- **Starting margin** of 26 % is about $689M. Cash after capital spending, software and stock pay was about 23 % of revenue. Adjusted profit points to about 28 %, because fast growth ties up cash in unpaid bills. I used a figure between them.
- **Compared with the past:** the five-year average is 22.4 %. The base case ends at 27 %, which is well above it. The reasons are the wider bank margin and growth in fund services. If the margin ends halfway back, the base case returns 8.4 % ([FINDING-416](../../findings/FINDING-416-margins-return-to-average.md)).
- **Base multiple** is 17, just below the company's own 17.7 today.
- **Claims** of $245M are for the part of Stratos that others own.
- **Shares** are 123.5M: 118.6M in October plus about 4.9M for options and awards. Buybacks are not modelled.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $85, or revenue without Stratos still grows 8 % in a year when markets are flat.

**The base case is broken if** any of these happens:
- revenue without Stratos grows less than 4 % for two quarters;
- the operating margin falls below 27 % for a year;
- LSV loses more than $15B to withdrawals in a year;
- a large bank or fund client leaves.

**Next review:** fourth-quarter results in late January 2027.

## Limits

- One point of margin changes the value by about $5 a share.
- **Rising markets flatter the last three years.** I cannot say exactly how much of the growth came from them.
- LSV pays out its profit in cash, and I value it at the same multiple as the rest. A fund manager losing clients may deserve less.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I read the latest quarterly and annual reports again on 2026-12-24. No input changed.

- **The starting margin needs the unpaid bills to be collected.** Cash alone supports 23 %, not 26 %. Bills owed to SEI grew by $143M in nine
  months, or about 20 %, while revenue grew 14 % last quarter. If the margin starts and ends 1.5 points lower, the base case returns 10.1 % a
  year. At 3 points lower it returns 7.9 %, no better than the index.
- **Watch this at the January results:** unpaid bills should grow no faster than revenue.
- **Other owners' shares are covered.** The balance sheet shows $323M, but that also includes outside investors in SEI's own funds, whose
  money is matched by the funds' assets. The $245M I use is for Stratos.

## Sources

SEC EDGAR, CIK 350894 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0000350894-26-000051
- 10-Q (Stratos, LSV, cash flow): 0000350894-26-000058
- Head of asset management: 0000350894-26-000061
- Retention awards: 0000929638-26-004666
