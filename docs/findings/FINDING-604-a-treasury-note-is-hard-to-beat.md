# FINDING-604: a plain Treasury note is hard to beat at these prices

- **Date** 2026-12-30
- **Session** Claude #464
- **Data** SEC filings, the prices already on the pages, and one day of the
  [Treasury's own yields](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve); no share return was looked up

**Answer: past cases do not show that a typical company here beats a 3-year Treasury note.** In 36 % of cases with complete figures a similar company did well
enough. With the missing cases counted, it could be anywhere from 28 % to 52 %. On 29 December 2026 the note yielded 4.86 % a year, and it returns your money in full if you hold it to the end. The pages compared themselves only with an assumed 8 % for the index, so this choice was missing.

## My own cases against the note

| Of the pages | Beat 4.86 % a year |
|---|---|
| Base case as written | 310 of 435 |
| Base case, with the margin halfway back to the company's five-year average and every recorded fault counted | 142 of 380 |
| Worst case on the page | 0 of 435 |

The second row is strict: it counts amounts that may never be paid ([ADR-497](../adr/ADR-497-apply-measured-corrections-together.md)).

## What similar companies did

For each page I asked how much its cash earnings must grow over three years to beat the note at the page's price. Then I counted how many past cases with a similar
margin grew that much. As in [FINDING-601](FINDING-601-base-cases-without-bought-growth.md), money spent on buying companies is charged 8 % a year.

| Middle page of 402 | Did not lose money | Beat the note | Beat 8 % a year |
|---|---|---|---|
| Past cases with complete figures | 44 % | **36 %** | 32 % |
| Every case without an end figure missed | 33 % | 28 % | 24 % |
| Every case without an end figure met it | 57 % | 52 % | 48 % |

- **On 42 of 402 pages, at least half of the past cases beat the note.** With purchases not charged, the middle page is at 47 % and not 36 %.
- **Of the 15 companies that still pass with every recorded fault counted, 14 can be compared, and 6 reach half:** Progress Software (57 %), Movado (55 %), Grand Canyon (54 %),
  La-Z-Boy, LKQ and First American (all 50 %).

## What it does not say

- **It is about one company at a time.** A few big winners lift the average of a whole group far above its middle. A basket, or the index, can
  beat the note although most of its members do not.
- The last row of the table is above half. The missing cases could therefore change the answer, although that needs every one of them to have done well.
- The price multiple at the end is the one from each page. When earnings are low for a while, buyers often pay a higher multiple, so the shares are probably somewhat too low.
- Past cases say nothing about a company's own prospects. They are not odds for any page. One company gives several cases with overlapping years.
- The 4.86 % is the Treasury's own estimate for a three-year note that day, not a price somebody paid. The return also depends on what the interest earns when it is paid out.
- It is before tax and before inflation, as are the returns on the pages.

**What changes:** the shortlist page and the dashboard now show the note's yield next to my base cases. No estimate, view or shortlist rule changes.

## The figure for every page, saved before its return is known

`by_page` in `result.json` holds the share of past cases that beat the note for each of the 402 pages. It was added on 30 December 2026, one day before the
[forward test of my estimates](../adr/ADR-507-forward-test-of-company-estimates.md) starts to measure returns. Of the 347 companies in that test, 322 have a figure.
It ranks them much like plain cheapness does (rank correlation 0.79) and less like my base cases (0.55). It is not a new test and has no pass mark. If ADR-507 shows
that one ranking worked, this one can be set beside it as a description.

**To repeat it:** `docs/evidence/FINDING-604/beats_a_note.py`; the figures are in `result.json`.
