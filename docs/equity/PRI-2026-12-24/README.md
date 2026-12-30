# Primerica (PRI): 2026-12-24

**View: follow closely; a very profitable seller of life insurance and funds at 10 times earnings, bought near a market high.** At $261.79 (close of 2026-12-24) the base case returns about 11.8 % a year for three years, against an assumed 8 % for the index.
If share prices fall by a third, the return is between −5 % and +1 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Primerica sells term life insurance, funds and annuities to middle-income families in the United States and Canada. It works through 147,058 licensed representatives, who are paid by commission and are not employees. It insures the lives itself, passes much of the risk to reinsurers, and sells other companies' funds.

| | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Income from continuing operations, $M | 591 | 720 | 751 | 799 |
| Shares bought back, $M | 375 | 425 | 450 | 466 |

- **It earns a lot on its capital:** 31 % on shareholders' equity last quarter.
- **It returns most of its profit.** Buybacks and dividends came to $159M last quarter, against $209M of net income. The share count is down 5 % in a year.
- **Funds and annuities are the growth.** Their profit before tax rose 21 % last quarter, and sales rose 19 %. Clients hold $140B.
- **Life insurance is not growing.** Policies issued fell 7 %, new licensed representatives fell 14 %, and the sales force fell 3 %. More clients than usual stop paying for their policies.
- **Life insurance profit fell 12 % last quarter.** Most of that came from a smaller yearly update of assumptions: a gain of $9M, against $23M a year before.
- **Debt is small:** $600M at 2.8 %, due in November 2031.
- **Leaders change on January 1.** The president becomes vice chairman, and the head of operations, who joined in 1984, becomes president. The chief executive stays.

**The main risk is the stock market.** Funds and annuities now bring 42 % of profit before tax. The company itself says that rising share prices have helped sales and fees since 2024.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −2 % | +5 % | +8 % |
| Final margin after tax, before interest (22.2 % today) | 16.5 % | 21.2 % | 23 % |
| Exit multiple of that profit | 8 | 11 | 13 |
| Claims, $M | 450 | 400 | 350 |
| Value per share | $172 | $365 | $502 |
| **Return a year from $261.79** | **−13.1 %** | **+11.8 %** | **+24.2 %** |
| Highest price today that earns 10 % a year | $129 | $275 | $377 |

**The trend most likely to break the base case** is a long fall in share prices:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Share prices fall by a third, exit multiple 9 | −5.1 % | $168 |
| Share prices fall by a third, exit multiple 11 | +0.5 % | $200 |
| Base business, exit multiple 9 | +5.6 % | $231 |

They are in `inputs-markets.json`, written before either file was run. In the fall, I assume that about 40 % of the profit from funds and annuities goes, and that life insurance profit holds.

- **Starting revenue** of $3,607M is last quarter's, for a full year.
- **Starting margin** adds back interest after tax. It leaves out most of the gain from updated assumptions.
- **Base margin** is one point lower than today's, because funds earn less on each dollar of sales than life insurance does.
- **Claims** are profit that the insurers must keep to support growth. An owner cannot take it out.
- **Cash** is left out. The parent company held $521M at the end of 2025, mostly to pay dividends, buy back shares and meet surprises. Counting it would add about $17 a share.
- **Shares** are 30.8M, including unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is near $230, or the sales force and policies issued both grow for two quarters.

**The base case is broken if** any of these happens:
- the licensed sales force falls below 140,000;
- clients take more money out of funds than they put in for two quarters;
- profit from life insurance falls more than 5 % in a year, apart from updated assumptions;
- a law or court treats the representatives as employees.

**Next review:** February 2027, with results for the year. The current buyback plan ends on December 31, so a new one should be announced around then.

## Limits

- Profit from life insurance rests on the company's estimates of deaths and cancelled policies. I cannot check them.
- I estimated the effect of a market fall. The company does not publish one that I found.
- Growth, margins and multiples are my judgement.

**Does the guess hold? Added 2026-12-30:** from 2007 to 2009 profit from funds and annuities fell 39 %, close to the 40 % assumed above, and needed until 2017 to recover. The lower stress figure, −5 % a year, is the more realistic one. See [FINDING-636](../../findings/FINDING-636-primerica-in-a-falling-market.md).

## Sources

SEC EDGAR, CIK 1475922 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001193125-26-447427; 10-Q: 0001193125-26-449402
- 10-K for 2025: 0001193125-26-082233; change of leaders: 0001193125-26-496806
