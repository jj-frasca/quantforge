# ADR-534 — Four ideas that time the market by what forecasters and banks say

- **Status** Accepted; frozen before any survey answer was compared with a return
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-500, ADR-533

## Context

The timing batch (ADR-500) used prices, yields and jobs. The project has never used what people *say* they expect. Survey answers
are not revised later, so the figures are the ones an investor could have read.

- Campbell and Diebold (2009, *Journal of Business & Economic Statistics*) found higher returns when the Livingston survey
  expected a weak economy, in data that ends in 2003.
- Greenwood and Shleifer (2014, *Review of Financial Studies*) found that investors expect most when later returns are low.
  They used other surveys.
- Chava, Gallmeyer and Park (2015, *Journal of Monetary Economics*) found lower returns after banks tightened lending standards.

## The ideas

Each holds 150 % of the money in US shares when its condition is true, and 50 % otherwise.

| Idea | Holds more when | Tested from | Why it might work |
|---|---|---|---|
| `gloomy_forecasts` | expected growth of industrial output over 12 months is below its past middle | February 1957 | Investors want more pay for holding shares when the economy looks weak. |
| `doubted_shares` | the expected 12-month rise in share prices is below its past middle | August 1962 | Forecasters expect most after shares have risen, and are then let down. |
| `forecasters_disagree` | the output forecasts are spread more widely than their past middle | February 1957 | Investors want more pay when nobody agrees on what comes next. |
| `easier_loans` | more banks eased than tightened standards for loans to larger companies | July 1990 | Cheaper credit reaches profits slowly. |

The past middle is the median of the 20 surveys before. Each idea has one setting.

## Options considered

1. Test once on the whole span and ask both halves to agree. Chosen. The surveys come twice a year, so the
   years after the papers alone would show very little. The result since 2004 is printed as well.
2. Test only later years, as in ADR-533. Those ideas act many times a year. These do not.
3. Fit a regression. It needs more choices and does not say what to hold.
4. Add the Michigan or Conference Board surveys. Their terms are not open.

## The data

- **Livingston survey**, Federal Reserve Bank of Philadelphia, files of December 2026. Its terms allow research use. Some content may be
  under copyright, so the public repository holds only checksums and results.
  - `output`: `MedianGrowthRate.xlsx`, sheet IP, `G_BP_To_12M`. `spread`: `Dispersion2.xlsx`, sheet IP, `IP_BPto12M_D2`.
  - `prices` to June 1990: `spi12` in `SPI_Medians.xls` against the starting value printed in the documentation. After that:
    sheet SPIF of `medians.xlsx`, `SPIF_12M` against `SPIF_BP`. June 1969 has no starting value, so the last choice stays.
- **Bank survey**, Federal Reserve Board, public domain, straight from federalreserve.gov: series `SUBLPDCILS_N.Q`.
- **When they were known:** many old Livingston surveys were printed in the first two weeks of July or January. So a June survey is used from
  the end of July, and a December one from the end of January. The banks' answers are printed inside
  the quarter, and are used from its end.
- **Returns:** the registered monthly French market and bill file of ADR-499.
- The table of all four columns has the checksum in `backend/scripts/survey_timing.py`.

**Known flaws.**

- I know the papers' results, and their years are part of the test.
- Forecasts turn gloomy around recessions. The choices change only 22 to 46 times, so there are few separate bets.
- The Philadelphia Fed no longer checks the share forecasts before 1990 and asks for caution. Before June 1990 they were for the
  S&P industrial index.
- Holding 150 % is research only. Taxes are left out.

## The test, run once to October 2026

- Costs and borrowing are those of ADR-500.
- Each idea must beat the market, and the market held at the idea's own average share. It takes the larger of the two p-values.
- An idea is **supported** if that p-value, adjusted for four ideas, is at or below 0.05, and it beats the matched market in both halves.
- A supported idea is not a lead. It would need a new test on the S&P 500 that counts every idea tried.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted months and changes, and printed no return.

## Consequences

- These answers will not be used for another try, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
