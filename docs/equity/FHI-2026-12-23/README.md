# Federated Hermes (FHI): 2026-12-23

**View: watch; cheap and steady, but half of revenue depends on cash funds.** At $58.78 (close of 2026-12-23) the base case returns about 9 % a year for three years, against an assumed 8 % for the index. If lower interest rates drain its cash funds, the shares return between −5 % and +3 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Federated Hermes manages $884B for savers and institutions. Of that, $650B is in money market funds and similar accounts, where people park cash.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,610 | 1,632 | 1,801 | 1,972 |
| Operating profit, $M | 388 | 362 | 514 | 548 |
| Operating cash − capital spending, $M | 304 | 343 | 295 | 386 |

- **Cash funds shrank last quarter.** Money market assets fell 4 % in three months, to $650B. They bring in 49 % of revenue.
- **Stock funds are at a record.** They hold $110.5B, up 17 % in a year. Funds that pick shares with computer models sell best.
- **It bought 80 % of FCP**, a property fund manager, in April for $216M in cash plus shares. It may owe up to $82M more.
- **It plans to cut about 200 jobs in London.** That should save $30M a year by the end of 2027 and cost $15M.
- **It returns most of its cash.** It spent $263M on its own shares in 12 months and pays $0.38 a share each quarter.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −6 % | +2 % | +5 % |
| Final owner-earnings margin (20 % today) | 14 % | 19.5 % | 21.5 % |
| Exit multiple of owner earnings | 7.5 | 10.5 | 12.5 |
| Value per share | $36 | $76 | $104 |
| **Return a year from $58.78** | **−15.4 %** | **+9.1 %** | **+21.1 %** |
| Highest price today that earns 10 % a year | $27 | $57 | $78 |

**The trend most likely to break the base case** is lower interest rates, which make cash funds less attractive. Revenue falls 2.5 % a year and the margin slips to 17 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Cash funds shrink, exit multiple 8.5 | −4.8 % | $38 |
| Cash funds shrink, exit multiple 10.5 | +0.4 % | $45 |
| Base business, exit multiple 8.5 | +3.4 % | $49 |

They are in `inputs-cashfunds.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 55 % of companies with similar margins did as well as this base case over three years, and 30 % did as badly as the stress case. For the base case: it asks for almost no growth in earnings. Against it: when interest rates were near zero, fund companies had to waive fees to keep savers from losing money.

- **Starting revenue** of $2,030M is last quarter's rate for a year.
- **Starting margin** of 20 % is about $406M: operating profit less 25.5 % tax, with a small deduction for partners' shares.
- **Base multiple** is 10.5, about the company's own multiple of 10.7 today.
- **Cash** of $431M includes $57M of investments. I left out $150M held inside funds it controls, and most of the outside owners' share in them.
- **Other claims** of $60M cover later payments for FCP and outside owners.
- **Shares** are 74.0M. Buybacks are not modelled.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $49, or money market assets hold above $640B through a full year of falling rates.

**The base case is broken if** any of these happens:
- money market assets fall below $600B;
- savers take more out of stock funds than they put in for two quarters;
- the company starts waiving fees on cash funds again;
- it makes another purchase larger than FCP.

**Next review:** fourth-quarter results in late January 2027.

## Limits

- One point of margin changes the value by about $3 a share.
- **A fall in share prices would hurt twice**: fees fall, and savers leave.
- New kinds of digital cash could compete with money market funds. I did not value that risk.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

- Results for the quarter to 2026-09-30: 0001056288-26-000028
- 10-Q (cash, debt, FCP, shares): 0001056288-26-000030
- London job cuts: 0001056288-26-000033
