# ADR-533 — Three ideas about the days of planned announcements

- **Status** Accepted; frozen before any return on these days was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-502

## Context

Several papers found that US shares earn much of their return around planned news about the economy.

- Lucca and Moench (2015, *Journal of Finance*): large gains in the day before a Fed decision, in data to March 2011.
- Savor and Wilson (2013, *Journal of Financial and Quantitative Analysis*): higher returns on days of inflation,
  jobs and Fed announcements, in data to 2009.
- Cieslak, Morse and Vissing-Jorgensen (2019, *Journal of Finance*): gains only in even weeks after a Fed
  meeting, in data to 2016.

The calendar batch (ADR-502) had no announcement dates. Many years have passed since each paper's data ended, so there is
now a fair test. It needs only an index fund and dates that are published in advance.

## The ideas

| Idea | Holds more on | Other days | Tested from |
|---|---|---|---|
| `fed_day` | the day of a planned Fed decision | 100 % | April 2011 |
| `report_days` | days of the jobs and consumer price reports, unless a Fed decision falls on them | 100 % | January 2010 |
| `fed_weeks` | weeks 0, 2, 4 and 6 of the Fed's cycle | 50 % | January 2017 |

"More" means 150 % of the money. Each idea has one setting. Weeks are counted as in the paper: sessions −1 to 3 from the
meeting, then 9 to 13, 19 to 23 and 29 to 33 after it.

## Options considered

1. Test only the years after each paper's data. Chosen. The earlier years are printed as background and decide nothing.
2. Test the whole span. The papers' own years would make a pass almost certain, and it would mean little.
3. Add more kinds of report, such as producer prices or output. More choices, and weaker claims in the papers.
4. Hold more only from the afternoon before the Fed's decision. That is closer to the first paper, but it needs prices within the day.

## The data

- **Fed meetings:** the last day of each planned meeting, from the Board's calendar pages. Meetings called at short notice and
  calls are left out. The meeting of March 2020 is left out too: it was cancelled two days before it began.
- **Reports:** release dates in the archive of the Bureau of Labor Statistics. Shutdowns delayed some
  reports in 2013 and 2025. The archive shows the day they came out, which had been announced by then.
- Both are in the public domain and are saved in `docs/evidence/ADR-533/dates.csv`.
- **Returns:** the registered daily file of ADR-502, for the whole US market.
- A report that came out while the exchange was shut is dropped. There are nine.

**Known flaws.**

- I know that later papers say the Fed-day gain weakened after 2015. I have not computed it.
- The calendar batch used the same daily returns with other days, on data to 2026 for its few survivors.
- There are only 124 Fed days in the test. A small real effect could be missed.
- Holding 150 % is research only. Taxes are left out.

## The test, run once

- Costs are those of ADR-502: 0.02 % of each trade, and the bill rate plus 0.5 % a year for borrowing.
- Each idea must beat the market, and the market held at the idea's own average share. It takes the larger of the two p-values.
- An idea is **supported** if that p-value, adjusted for three ideas, is at or below 0.05, and it beats the matched market in
  both halves of its test.
- A supported idea is not a lead. It would need a new test on the S&P 500 that counts every idea tried.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted days and printed no return.

## Consequences

- The dates will not be used for another try, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and evidence. The finding stays.
