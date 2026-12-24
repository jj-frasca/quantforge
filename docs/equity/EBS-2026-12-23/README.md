# Emergent BioSolutions (EBS): 2026-12-23

**View: avoid for now; the shares are a bet on replacing debt that falls due in 2028.** At $5.51 (close of 2026-12-23) the base case loses about 1 % a year for
three years, against an assumed 8 % for the index. If naloxone keeps falling and governments order less, the shares are worth nothing in this model. The
bull case pays about 40 % a year. That gap comes from debt, not from a cheap business.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Emergent sells smallpox, anthrax and botulism products, mostly to the US government for its emergency stockpile. It also sells Narcan, a nasal spray that reverses
opioid overdoses (naloxone).

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,049 | 1,044 | 743 | 649 |
| Operating profit, $M | −726 | −109 | 100 | −180 |
| Owner earnings, $M (operating cash + interest − capital spending − stock pay) | −213 | 82 | 191 | 208 |

- **The recent cash is not repeatable.** Selling down stock gave $63M in the nine months to September. I start from about $65M a year instead.
- **Narcan is shrinking fast.** Naloxone sales fell 43 % in 2025 and 26 % in the first nine months of 2026. Cheaper copies are on sale, and prices are
  falling. The company wrote off $191M of the product's value in June.
- **The third quarter was weak.** Revenue fell 52 % and adjusted profit (EBITDA) was a loss of $5M. The company blames the timing of government orders for much of it.
- **The forecast was cut twice.** It now expects 2026 revenue of $600M to $645M, against $720M to $760M in February. Adjusted profit should be $110M to $140M.
- **The main smallpox vaccine contract is running down.** The yearly orders were $120M in 2023, $100M in 2024 and $56M in 2025. The ten-year contract began in 2019.
- **The debt has a trap.** $365M of notes at 3.875 % fall due in August 2028. The $150M bank loan runs to 2031, but it falls due 91 days before the notes unless they are
  almost repaid or the company holds enough cash to repay them with $75M to spare. Cash was $176M.
- **New debt is dear.** The bank loan costs at least 9.25 %. It also requires total debt of no more than 5.25 times yearly profit.
- **It has bought back its own debt cheaply.** It paid $68M for $75M of notes. It also spent $18M on its own shares at about $9.
- **The finance chief retires on December 31.** An interim replacement takes over.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −12 % | 0 % | +4 % |
| Final owner-earnings margin before interest (10.5 % today) | 4 % | 11 % | 14 % |
| Exit multiple of owner earnings | 6 | 7.5 | 10 |
| Value per share | $0 | $5.30 | $15 |
| **Return a year from $5.51** | **−100 %** | **−1.2 %** | **+39.7 %** |
| Highest price today that earns 10 % a year | $0 | $4.00 | $11.30 |

**The trend most likely to break the base case** is that Narcan keeps falling while the government orders less. Sales then fall 7 % a year and the margin drops to 7 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Orders shrink, exit multiple 7.5 | −100 % | $0 |
| Orders shrink, exit multiple 9.7 | −47.0 % | $0.60 |
| Base business, exit multiple 9.7 | +13.7 % | $6.10 |

They are in `inputs-orders.json`, written before either file was run.

- **Starting revenue** of $622M is the middle of the company's 2026 forecast.
- **Starting margin** is $125M of adjusted profit, less $16M of capital spending, $19M of stock pay and about $25M of tax. One-off redundancy costs are left out.
- **Base multiple** is 7.5, below today's 9.7, because the main smallpox contract ends around the final year.
- **Interest** of $30M a year has little tax relief. It leaves room for dearer debt in 2028, but not for a full replacement at 10 %.
- **Shares** are 54M: October's 51.4M plus an allowance for awards. Warrants on 2.5M more start at $9.88, so they matter only in the bull case.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the 2028 notes are replaced or mostly repaid, and naloxone sales stop falling for two quarters.

**The base case is broken if** any of these happens:
- the 2027 forecast has adjusted profit below $100M, which would put total debt near the bank's limit;
- the government skips a yearly smallpox or anthrax order;
- naloxone sales fall by more than 20 % again in 2027;
- there is no plan for the 2028 notes by August 2027, when they become a current debt.

**Next review:** late February 2027, with fourth-quarter results and the 2027 forecast.

## Limits

- One point of margin changes the value by about $1.10 a share, a fifth of today's price.
- Government orders arrive in lumps. One quarter says little in either direction.
- Stock of $281M could release more cash than I assume.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1367644 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and forecast: 0001367644-26-000110; 10-Q: 0001367644-26-000112
- 10-K for 2025: 0001367644-26-000015; finance chief: 0001367644-26-000098
