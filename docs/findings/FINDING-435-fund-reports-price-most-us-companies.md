# FINDING-435: fund reports give free prices for about 2,400 US companies, back to 2004

- **Date** 2026-12-26
- **Session** Claude #455
- **Corrects** the last claim of [FINDING-434](FINDING-434-annual-report-values-are-not-prices.md), that the project
  has no free source of real prices for companies outside the S&P 500

**Answer: the source exists.** Two large fund families, Vanguard and CREF, print nearly every US stock they own in
their SEC reports, with the number of shares and the value. Value divided by shares is the price on the report date.
[ADR-474](../adr/ADR-474-sec-fund-filings-as-month-end-price-source.md) already uses this for S&P 500 members. The same reports cover five times as many companies.

**How it was measured.** I read both families' reports on nine dates and matched names to SEC company numbers, using
the names companies filed under at the time. A price counts only if both families agree on it within rounding plus one cent.

| Date | Companies priced by either | Companies priced by both, in agreement | Share classes that agree | Agreed companies gone by the next date |
|---|---|---|---|---|
| 2004-12-31 | 3,640 | 2,470 | 2,485 of 2,489 | 224 |
| 2006-06-30 | 3,735 | 2,484 | 2,489 of 2,495 | 539 |
| 2008-12-31 | 3,115 | 2,197 | 2,200 of 2,207 | 175 |
| 2010-12-31 | 3,438 | 2,448 | 2,452 of 2,453 | 279 |
| 2012-12-31 | 3,270 | 2,392 | 2,395 of 2,400 | 182 |
| 2014-06-30 | 3,613 | 2,458 | 2,461 of 2,464 | 300 |
| 2016-06-30 | 3,417 | 2,463 | 2,468 of 2,471 | 492 |
| 2019-12-31 | 3,432 | 2,457 | 2,465 of 2,467 | 359 |
| 2022-06-30 | 3,598 | 2,327 | 2,340 of 2,340 | – |

**Why it matters.** The lists were printed at the time, so they include companies that later failed or were bought.
Current price lists leave those out, and tests on them look better than they should.

**What it does not give yet.**

- **Only quarter-ends.** Both families file for every quarter from 2004 to early 2019. After that the text reports are
  half-yearly, and the other quarters would come from the monthly holdings forms, not checked here for these companies.
- **No splits, dividends or final payments.** A price change across a split is not a return. ADR-475, 477 and 478 solved
  this for S&P 500 members only.
- **The last price of a vanished company is up to three months before its end.** The loss or gain after it is unknown.
- **"Gone" is a count of names and numbers that no longer appear.** It includes companies that moved to a new SEC number
  under a new name, so it is somewhat too high.
- **About one name in ten did not match** a company number in a check on three of the dates. Those are left out, and the
  reason is usually spelling.

**What was looked at.** Prices were compared between families on the same date only, never between dates. No return was
computed and no idea was tested. The count stays at 138 ideas in 178 settings.

**To repeat it:** `docs/evidence/FINDING-435/measure_coverage.py`; `coverage.json` there holds the counts and the
SHA-256 of every file read.

**Next:** find splits from the reports themselves. A total-market index fund changes most positions by about the same
proportion in a quarter, so a split should show as a jump in shares held with an opposite move in price.
