# FINDING-606: is 8 % a year right for the index?

- **Date** 2026-12-30
- **Session** Claude #464
- **Data** the Federal Reserve's [Financial Accounts](https://www.federalreserve.gov/releases/z1/) of 10 December 2026 and the
  [Treasury's own yields](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve) of 29 December; no price or share return was read

**Answer: it is one to two points hopeful, but not out of reach.** All 435 company pages assume that the index earns 8 % a year. If share prices keep pace with the
economy and get neither dearer nor cheaper, today's figures point to about 6 to 7 %.

## The sum

What holders of all shares earn is what companies pay out, plus growth, plus any change in how dear shares are. I leave the last part at zero.

| Part, a year | |
|---|---|
| Dividends, against the value of the shares | 1.8 % |
| Shares bought back, less new shares sold, average of five years | 0.8 % |
| Inflation that Treasury prices imply for ten years | 2.2 % |
| Growth after inflation, my assumption | 2.0 % |
| **Return** | **6.7 %** |

- With growth after inflation of 1 % the sum is 5.7 %, and with 3 % it is 7.7 %.
- Over the past year companies sold almost as many shares as they bought back. With that figure in place of the average, the sum is 6.1 %.
- A ten-year Treasury note pays 5.07 %. By this sum shares would pay 1 to 2 points more than that for their risk.

## What 8 % needs

- **Growth of 5.4 % a year before inflation is taken off.** The economy grew 5.6 % a year over the last ten years, with the high inflation of 2021 and 2022, and 4.4 % a year
  over the last twenty. Of 256 ten-year spans since 1952, 162 grew enough.
- **Or shares that get dearer.** They already cost much for what they earn: profit after tax is 3.5 % of their value. If they got cheaper, the return would be lower than the sum.

## What this means for the pages

- **The company estimates do not change.** Each page works from the company's own figures and its own price multiple, not from the 8 %.
- **The bar stays at 8 % for the index and 10 % for a company.** A lower bar would let more companies through, and
  [FINDING-601](FINDING-601-base-cases-without-bought-growth.md) shows that my cases already lean hopeful.
- "Beats the index" on a page means "beats 8 %". That is stricter than beating what I now expect from the index.
- The [forward tests](../adr/ADR-507-forward-test-of-company-estimates.md) compare the companies with what the index really earns, so this assumption does not touch them.

## Limits

- **This is arithmetic, not a forecast that has been tested.** Changes in how dear shares are have moved ten-year returns by many points in both directions.
- The accounts cover all US companies outside finance, private ones included. The S&P 500 is different: private companies pay out more of their profit, and large listed ones buy back more.
- That companies' payments grow as fast as the economy is an assumption. The inflation figure also holds a small payment for risk.
- The share-sale series was used in [ADR-536](../adr/ADR-536-share-owners.md), which rules out another timing try. This is not one: no rule was tested and nothing was compared with a return.

**What changes:** the equity README says what the 8 % stands for. No estimate, view or shortlist rule changes.

**To repeat it:** `docs/evidence/FINDING-606/index_return.py`; the few columns it needs are in `accounts.csv`.
