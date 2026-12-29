# Artisan Partners (APAM): 2026-12-24

**View: avoid for now; it looks cheap, but clients are leaving quickly.** At $31.74 (close of 2026-12-24) the base case returns about 5.7 % a year for three years, against an assumed 8 % for the index. That already assumes
that withdrawals slow by more than half. If they run at 14 % of assets a year, the loss is 6 % to 12 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Artisan runs stock and bond funds, mostly for institutions, through separate teams of investors.

| | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 975 | 1,112 | 1,197 | 1,259 |
| Operating profit, $M | 304 | 367 | 400 | 420 |

- **Profit looks healthy because markets rose.** Clients took out $24.2B more than they put in during nine months of 2026. That is 13 % of what Artisan managed in January.
- **Assets are still falling.** They were $183.4B in June, $168.7B in September and $164.2B in November. Revenue follows, since fees are about 0.68 % of assets.
- **Some of it was one-off:** $5.9B from one large client and $1.9B from closing a team. Without those, the pace is still about 12 % a year.
- **Another client seems to have left in November.** The US small-company growth strategy fell from $2.3B to $1.1B in that month.
- **Recent results explain part of it.** The global growth strategy earned 2.0 % in a year, against 16.8 % for its index, and trails over five years too. The two largest strategies, 54 % of assets, were level with their
  indexes for the year.
- **Credit and other newer strategies are growing.** They took in $3.2B in nine months, far less than stock funds lost.
- **It pays out most of its cash.** The last quarterly dividend was $0.88 a share. It will fall with profit.
- **Debt is small:** $190M, against $352M of cash.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −10 % | −2 % | +5 % |
| Final owner-earnings margin (24.5 % today) | 17 % | 23.5 % | 26.5 % |
| Exit multiple of owner earnings | 6 | 9 | 12 |
| Value per share | $17 | $37 | $63 |
| **Return a year from $31.74** | **−19.1 %** | **+5.7 %** | **+25.5 %** |
| Highest price today that earns 10 % a year | $13 | $28 | $47 |

**The trend most likely to break the base case** is that clients keep leaving. Net withdrawals of 14 % of assets a year, with markets adding 6 %, cut revenue by 8 % a year and the margin to 19 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Withdrawals of 14 % a year, exit multiple 7 | −11.5 % | $17 |
| Withdrawals of 14 % a year, exit multiple 9 | −6.4 % | $20 |
| Base business, exit multiple 7 | −0.3 % | $24 |

They are in `inputs-withdrawals.json`, written before either file was run.

- **Starting revenue** of $1,110M is November's assets times 0.68 %. It is 12 % below the last year's.
- **Starting margin** of 24.5 % is an operating margin of about 32.5 % after 24.7 % tax. Last quarter's 35.5 % came with more assets. I assume that half of costs fall with revenue.
- **Base multiple** of 9 is about the company's own today, 9.1.
- **Cash** of $325M is cash after bonuses owed, plus 75 % of its own fund stakes, after setting some aside for staff awards.
- **Tax savings owed** to earlier partners ($265M) are left out, together with the $331M tax asset that pays for them.
- **Shares** are 81.7M, including partners' units.

## Compared with other fund managers

| Latest quarter | Artisan | [Virtus](../VRTS-2026-12-24/README.md) | Cohen & Steers |
|---|---|---|---|
| Net client money, $B | −10.6 | −6.1 | +1.6 |
| As a share of assets at the start | −5.8 % | −4.0 % | about +1.7 % |
| Price ÷ adjusted earnings, last quarter for a year | 7.7 | 4.4 | 17.7 |

**The low prices match the withdrawals.** Cohen & Steers, where clients are adding money, costs more than twice as much. I have not valued it.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** net withdrawals fall below $3B a quarter for two quarters, or the price is near $20.

**The base case is broken if** any of these happens:
- assets fall below $150B;
- either of the two large value teams loses its leader or lags its index for two years;
- the fee rate drops below 0.65 %.

**Next review:** early February 2027, with fourth-quarter results. Monthly assets come out around the tenth of each month.

## Limits

- **Markets matter as much as clients.** Each 5 % move in asset values changes revenue by about 5 %.
- November's fall is my reading of assets by strategy. The company does not give monthly withdrawals.
- `margins.json` includes trades inside funds it controls, so its yearly figures jump around.
- Growth, margins and multiples are my judgement. Prices are Yahoo closes.

## Second check

The peer agent replayed the arithmetic and checked the cash on 2026-12-24. No input changed.

- **The cash may be about $48M too high.** I counted some investments that are held against staff awards ($29M), and left out money promised to its own private funds ($46M, and up to $30M later, counted at a quarter).
  Without both, the base case returns about 5.1 % a year, not 5.7 %.
- **A growth strategy that halves in a month is not proof that one client left.** The company has not explained it.

## Sources

SEC EDGAR, CIK 1517302 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001517302-26-000129; 10-Q (returns, fees, tax savings owed): 0001517302-26-000133
- Assets in September, October and November: 0001517302-26-000126, 0001517302-26-000135, 0001517302-26-000138
- Cohen & Steers results: 0001284812-26-000195
