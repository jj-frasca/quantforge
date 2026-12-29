# ADR-530 — Three ideas from what factories, mines and utilities produce

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-506, ADR-528, ADR-529

## Context

The Federal Reserve Board publishes every month how much each US industry produced, and how much
of its capacity was in use. The figures come out in the middle of the next month, often before
companies report. The detailed files start in 1972. The project has never used them.

## The ideas

| Idea | Holds industries with | Why it might work |
|---|---|---|
| `output_growth` | the largest rise in output over 12 months | Output shows demand before company reports do, and investors notice slowly. |
| `quiet_growth` | output that rose most compared with the share price: the rank of output growth, less the rank of the 12-month share return | Growth that the price has not followed may be news not yet priced. |
| `idle_plant` | the lowest use of capacity, against their own average of the last 60 months | Companies stop building when plant stands idle, so profits then recover. |

Each has one setting. The first and the last often point to opposite industries, so at most one of them is likely to hold.

## Options considered

1. Test all three once on the whole span, and require both halves to agree. Chosen, as in ADR-528 and ADR-529.
2. Use the figures as first published. That would be the honest input. I found no free file of them by industry
   that the project may use. FRED's archive is closed to it.
3. Add service industries from consumer spending records. Those measure something else, so they would be another idea.

## The data

- **Figures:** the Board's G.17 files `ip_sa.txt` and `utl_sa.txt`, seasonally adjusted, downloaded on 2026-12-29
  from federalreserve.gov. The Board places its data in the
  [public domain](https://www.federalreserve.gov/disclaimer.htm). `docs/evidence/ADR-530/` holds its own
  lines, unchanged, for the series used, from 1972.
- **Industries:** 31 of Ken French's 49 industries that make things, mine or supply power, paired by name in
  `backend/scripts/output_batch.py`. I chose the pairs without seeing a return.
- **Timing:** a decision at the end of a month uses figures up to the month before.
- **Returns:** the same French industry and market files as ADR-499.

**Known flaws.**

- **The Board revises its figures every year,** using surveys that came later. This test therefore knows
  things that an investor did not. That can flatter an idea. It is unlikely to hide a strong one.
- The capacity file has only 23 groups for the 31 industries. Industries in one group share a score, and the
  order of French's file decides between them.
- US output is not the same as the sales of listed companies, which also produce abroad.
- The French returns are today's revised history, and are familiar from earlier batches.

## The rule and the test

Each month, hold the 10 industries that rank highest, in equal parts. Trading costs 0.1 % of
each amount bought or sold, and the portfolio pays it out of its own money. The run stops if a
held industry has no return, or if fewer than 25 industries can be ranked. One run ends in October 2026.
The two growth ideas start in January 1974, and idle plant in February 1977.

An idea is **supported** only if all of these hold:

1. its p-value against the whole US market, by ADR-499's test, is at or below 0.05 after Holm's
   adjustment for three ideas;
2. its gap to the market is positive in both halves of its span;
3. it also beats the 31 industries held in equal parts.

The return weighted by market value is reported and decides nothing.

## What a result would mean

- **Support would mean little by itself,** because of the revisions. A new record would first need figures as they
  were published at the time, then a comparison with the S&P 500 total return and with each industry's own
  12-month trend, and every gate, including the count of all ideas tried.
- **Failure ends the ideas.** I will not try other spans, pairs or cut-offs.
- **Power:** a true ratio of 0.3 passes less than half the time.

## Consequences

- The test shared by ADR-529 and this record moves to `backend/app/research/lab/one_look.py`. It gives
  ADR-529's published numbers again.
- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, table and tests. The finding stays.
