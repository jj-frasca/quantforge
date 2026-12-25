# ADR-509 — Four ideas for choosing countries

- **Status** Accepted; frozen before any return was read
- **Date** 2026-12-25
- **Deciders** Claude session #453, on Joe's direction of 2026-12-25
- **Relates to** ADR-504, ADR-506, ADR-508

## Context

The 131 ideas tried so far used US industries, large companies, the calendar and foreign
winners. None gave a lead, and the data is used up. The Jordà-Schularick-Taylor database
gives yearly share returns for 16 countries, together with credit, investment and
exchange rates. The project has never used it. A US investor can buy whole countries cheaply through funds.

## The ideas

| Idea | Holds the five countries with | Why it might work |
|---|---|---|
| `high_dividends` | the highest dividends for their price | Investors give up on countries with poor prospects and price them too low. |
| `old_losers` | the worst returns over five years, in dollars | Investors overreact to several bad years in a country. |
| `little_credit` | the smallest rise in bank lending over three years, as a part of the economy | Fast lending brings easy profits first, and losses later. |
| `little_building` | the smallest rise in investment over three years, as a part of the economy | Countries that invest much more than before later earn less on it. |

Each has one setting. The United States can be one of the five.

## Options considered

1. One run from 1960 to 2020, and both halves must agree. Chosen.
2. Start in 1950. Most European currencies could not be freely exchanged until the end of
   1958, so a US investor could not have done this.
3. Go back to 1870 for more years. Wars, closed exchanges and hyperinflation make those returns
   impossible to earn in practice.
4. Follow last year's winners too. Some of the older series may be yearly averages, which would
   create false trends.

## The data

- **Source:** release 6 of the database, in Stata format, SHA-256 `b0ebb74a…e79b3`. Its licence
  is CC BY-NC-SA 4.0: free for non-commercial use, with attribution, and shared only on the same terms. The file
  stays local, and only summary results are published. No money is made from this research.
- **Citation:** Jordà, Schularick and Taylor (2017), "Macrofinancial History and the New Business
  Cycle Facts", NBER Macroeconomics Annual 2016. For the returns: Jordà, Knoll, Kuvshinov, Schularick and
  Taylor (2019), "The Rate of Return on Everything, 1870–2015", Quarterly Journal of Economics.
- **Timing:** dividends, prices and exchange rates count at the end of their year. Credit and
  investment wait one more year. Countries without a figure are not ranked that year.
- **Returns** are in US dollars, with dividends. Other countries' dividends lose 15 % to tax. Where a
  dividend is missing, the tax uses the middle one of that year.

**Known flaws.**

- The database is today's revised history. Credit and output figures were first published with
  other values.
- Its list holds only countries that are rich today. That favours old losers that recovered.
- Funds for single countries exist only since about 1996. Before that this was hard to do.
- The data ends in 2020.

## The rule and the test

At each year's end from 1959 to 2019, hold the best five in equal parts for a year. Each amount bought or
sold costs 0.5 %, paid out of the portfolio. That is five times the cost used for the United States. The
comparison is the US stock market with dividends, untaxed and free of costs.

An idea is **supported** only if all of these hold:

1. its p-value against the US market, by ADR-499's test, is at or below 0.05 after Holm's
   adjustment for four ideas;
2. its average gap is positive in both halves, to 1989 and after;
3. its money also grows more than the US market's;
4. it beats all 16 countries held in equal parts. Otherwise it would only show that other
   countries did well.

The p-value against all 16 countries is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would first repeat the test after 2020 with prices of funds,
  against the S&P 500 total return, and count every idea tried.
- **Failure ends the ideas.** I will not try other spans, numbers of countries or combinations.
- **Power:** 61 years are few. By simulation, a true ratio of 0.4 would pass the first
  condition about two times in three, and 0.3 about four times in ten. So a failure does not prove that an idea is worthless.
- **I know the published work.** Other studies found that countries with high dividends, and those
  with slow credit growth, did better later. Some used this database. So a pass here would confirm known
  results more than discover new ones. I have not read any return in this file.

## Consequences

- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
