# ADR-547 — The month-end rule in three new countries

- **Status** Accepted; frozen before any month-end return of these countries was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-543, ADR-544, FINDING-537

## Context

ADR-544's rule held up: ten-year notes of the UK, Germany, Japan and Canada, held on top of US shares for each month's last five trading days, earned 1.6 points a year more (p 0.006).
Canada carried much of it, and the gain has faded since 2019. ADR-544 named the fair next step, a test of its own in countries it did not use.

## The rule, unchanged

Hold 100 % of the money in US shares. For each month's last five trading days, hold ten-year government notes worth another 100 % on top, in equal parts across the countries that have data. Hold nothing on the other days.
The window, size and costs are ADR-544's, and the same code runs them. **It is a second test of an idea already counted**, so the number of ideas stays the same.

## Options considered

1. Sweden, Switzerland and Australia. Chosen: their central banks publish free daily yields for the whole curve or most of it, over at least 27 years.
2. Norway: its free daily file starts in 2019. New Zealand: the site refuses programs. Denmark: the data did not load.
3. France, Italy or Spain. Their markets trade with Germany's, so they are not fresh.
4. Prices of Canadian bond funds. They would show whether Canada's gain is in real prices, but on years already used.

## The data

| Country | Source | Months tested | Notes |
|---|---|---|---|
| Sweden | Riksbank, `SEGVB10YC`, `SEGVB7YC`, `SETB6MBENCH` | April 1990 to October 2026 | The nine-year yield lies between the seven and ten-year ones. The six-month bill pays for the note. Yields are of coupon bonds, treated as zero-coupon ones, as for Japan in ADR-544. |
| Switzerland | Swiss National Bank, `rendoblid` | April 1998 to July 2025 | Zero-coupon yields. Before 1998 they are weekly, and the series stopped in July 2025. |
| Australia | Reserve Bank of Australia, table F17 | August 1992 to October 2026 | Zero-coupon yields, continuously compounded. |

- Yields that compound yearly are changed to continuous compounding. I assumed this for Switzerland, where I found no statement. The difference is tiny at its low yields.
- A Swedish bill yield is missing on 41 days, and the last one stands in.
- Australia has three wrong-looking days, all on New South Wales holidays in the first week of a month. None lies in a tested window or at a month's end.
- The table stays outside the public repository. Its checksum is in `backend/scripts/month_end_new_countries.py`.

**What I have seen already.** ADR-543's and ADR-544's results. No split of a month in these three countries, here or in a paper.

**Known flaws.**

- Bond markets move together, so this is not fully separate from ADR-544's test.
- I have not checked each country's index rules.
- Swedish yields swung widely in the currency crisis of 1992. Those months stay in.
- Futures on Swedish and Swiss notes trade less than the four in ADR-544, so the cost of 0.02 % a trade may be too low there.

## The test, run once

- It **holds up** only if all of these are true:
  - it passes ADR-535's rule, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves;
  - at least two of the three countries gain by themselves;
  - it earns more than holding the same average amount of notes on all days.
- If any is false, the ledger will say that the idea was supported once and then failed.
- If all are true, the ledger will say that it was supported twice. That is still not a lead. A lead needs prices that somebody traded and the limit that counts all ideas.
- I read the reviewer's notes in a separate step before the run.

## Consequences

- I will not try other windows, maturities or weights on these yields.
- `month_end_abroad.py` now shares its last step with the new module. ADR-544's rule and saved result do not change, and its test is not run again.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
