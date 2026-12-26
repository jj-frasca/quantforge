# FINDING-435: fund reports give free prices for about 2,400 US companies, back to 2004

- **Date** 2026-12-26
- **Session** Claude #455
- **Corrects** the last claim of [FINDING-434](FINDING-434-annual-report-values-are-not-prices.md), that the project
  has no free source of real prices for companies outside the S&P 500

**Answer: a usable source of prices exists, but not yet of returns.** Two large fund families, Vanguard and CREF, print nearly every US stock they own in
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

**Why it matters.** The lists were printed at the time, so they include companies that later disappeared.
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

- **A mark is not a trade.** Funds may use the official close, the last sale, the middle of the closing bid and ask, or
  an estimate when a stock did not trade. Two families can use the same pricing service, so agreement supports a price
  but is not independent proof, and it does not show that anyone could have traded there.
- **The reports come out weeks after the date they show.** A mark can measure a result afterwards. It must never be used
  to choose stocks before the report was public.

**Can the share counts show splits?** Only as a first pointer. An index fund changes most positions by a similar
proportion in a quarter, so I compared each position's change with the typical one in Vanguard's largest fund, from
December 2012 to December 2018.

- Of 46 splits already confirmed in ADR-475, 37 show clearly and 8 could not be matched by name. One does not show:
  Alcoa in 2016, where a reverse split came with a spin-off.
- But 4,750 of 84,261 changes lie near some split ratio. I did not check what caused each one. Share issues, mergers and
  changes to the index can all do it. **A share count alone therefore does not prove a split.** Even with a matching price it can mislead. If both
  funds double a position while the price halves, the holder lost half; after a real 2-for-1 split, nothing.
- So every split used in a test needs its ratio and date from the company's own filing. Unconfirmed cases must be left
  without a return.

**What was looked at.** Prices were compared between families on the same date only, never between dates. No return was
computed and no idea was tested. The count stays at 138 ideas in 178 settings.

**To repeat it:** `measure_coverage.py` and `check_share_counts.py` in `docs/evidence/FINDING-435/`. The counts are in
`coverage.json` and `share_counts.json`, with the SHA-256 of every file read for the first.

**Before any idea is tested on this source:** confirm splits, dividends and final payments from company filings, leave
out every company in a sealed study before its data is read, and fix the test in advance.
