# ADR-544 — Notes in the last five days of each month, in four other countries

- **Status** Accepted; frozen before any month-end return of these countries was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-537, ADR-543, FINDING-532

## Context

FINDING-532 tested US ten-year notes in each month's last five days, on the years after the paper. It gained 2.2 points a year and missed its limit by a little (p 0.069).
That span was short. Those years are used up, and another try on them would be bending the rule.

The cause should not stop at the border: bond indexes in most countries are renewed at the month's end, and funds that follow them must then buy longer bonds.
Hartley and Schwarz looked only at US notes. So other countries give a fresh and much longer test.

## The idea

`month_end_abroad` keeps 100 % of the money in US shares. On top it holds ten-year government notes of the UK, Germany, Japan and Canada, in equal parts and worth another 100 %, for each month's last five
trading days, and nothing on the other days. The window, size and trading cost are those of ADR-543. **It counts as a new idea**, so the ledger grows by one.

## Options considered

1. The four countries of ADR-537. Chosen, because I picked them before I knew of this idea.
2. Only years after 2018, as in ADR-543. Not needed: no paper that I know of chose this rule on these countries.
3. Add countries such as Australia or Sweden. That may come later as a test of its own.
4. Another window or maturity. That would be choosing after a near miss.

## The data

- Daily government yields for one, nine and ten years, from the same four publishers and under the same terms as in ADR-537: Bank of England (January 1990), Bundesbank (August 1997), Japan's Ministry of Finance
  and Bank of Canada (both before 1990), to October 2026. The table stays outside the public repository. Its checksum is in `backend/scripts/month_end_abroad.py`.
- **Return:** a ten-year zero-coupon note bought at one day's yield and sold at the later day's yield for its shorter life. It is paid for at the one-year yield, as in ADR-537.
- Checks: no month lacks a country once its data starts, and every month has at least 14 days. Canada has one odd value, on 26 November 1993, which lies inside a window and not at either end of it.

**What I have seen already.** FINDING-526 gave the monthly gains of five-year notes in these countries. I have not seen any split of a month, here or in a paper.

**Known flaws.**

- Yields from fitted curves are not trades. Prices at the close may be off for a day.
- **I have not checked each country's index rules.** If an index is renewed every day, the cause is absent there.
- Bond markets move together, so the four countries are fewer than four separate tests.
- Japan's yields are for coupon bonds and are treated as zero-coupon yields.
- Currency effects on the gain are left out.

## The test, run once from January 1990 to October 2026

- Costs: 0.02 % for each trade, twice a month. Futures on these notes usually cost less.
- The idea **holds up** only if all of these are true:
  - it passes ADR-535's rule, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves;
  - at least three of the four countries gain by themselves;
  - it earns more than holding the same average amount of notes on all days.
- If any is false, the ledger will call it rejected.
- A pass is not a lead. It would need real prices and a test against the S&P 500 that counts every idea tried, which is now 177.
- I read the reviewer's notes in a separate step before the run.

## Consequences

- I will not try other windows, maturities or weights on these yields.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
