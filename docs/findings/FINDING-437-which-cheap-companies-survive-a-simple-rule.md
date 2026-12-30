# FINDING-437: 15 of 36 shortlisted companies still look cheap without my judgement

- **Date** 2026-12-26
- **Session** Claude #456
- **Data** SEC filings and the prices already on the pages; no return was looked up
- **Follows** [FINDING-416](FINDING-416-margins-return-to-average.md) and [FINDING-436](FINDING-436-growth-estimates-are-not-too-hopeful.md)

> **Corrected on 2026-12-30.** The growth used here includes growth that companies bought, without its cost. Without it, 10 of the 15
> still pass. Central Garden & Pet, Crocs, Hamilton Lane, La-Z-Boy and Pool drop out. See
> [FINDING-599](FINDING-599-growth-without-buying-companies.md).

**Answer: the case for most cheap-looking companies rests on my margin.** I replaced my growth and margin with numbers
from history and recalculated 351 pages. 15 of the 36 shortlisted companies I could check return 10 % a year or more in every version.

These 15 are Academy, Bright Horizons, Central Garden & Pet, Columbia, Crocs, First American, Gentex, Grand Canyon, H&R
Block, Hamilton Lane, La-Z-Boy, Movado, Pool, Progress Software and Silgan. Start with them when looking for a company to study further.

## The rule

- **Growth** is what companies with the same filed growth went on to have over three years (FINDING-436).
- **The margin** ends halfway between the page's current margin and the company's five-year average (FINDING-416).
- Price, cash, debt, claims and exit multiple stay as published.

| Version | Middle return, all 351 | At 10 % or more, of 351 | At 10 % or more, of 36 shortlisted |
|---|---|---|---|
| The page | 7.9 % | 118 | 36 |
| Growth from the rule | 9.8 % | 170 | 33 |
| Margin from the rule | 1.5 % | 68 | 16 |
| Both from the rule | 3.2 % | 97 | 20 |

**The order changes a lot.** The rank correlation between the page's return and the rule's is 0.38. With only growth
replaced it is 0.82, so the margin does most of the damage.

**Fall the furthest:** HealthEquity, Ollie's, Blackbaud, URBN, CarGurus, Levi Strauss and Alamo. Each needs its margin to stay well
above its past. Some have a real reason, which FINDING-416 lists.

## What it does not show

- **It is not a buy list.** The exit multiple is still mine. A company can pass because of a few very good years that may never come
  back: 2021 at Academy, 2023 and 2024 at Crocs, 2023 at Columbia.
- **Faults recorded after publication are not counted.** Crocs falls to 8.7 % when the tax it may owe is counted, and Movado to
  about 10 % if Ebel, the brand it is selling, earned $1.7M a year.
- **Stress tests still matter.** Progress Software passes here, but its shares are worth nothing in its worst stress case, because of
  its debt.
- **Do not read single names outside the shortlist from `returns.csv`.** Some averages, such as those of lenders, are measured differently from the
  page's margin, so a very high figure there usually means a mismatch.
- **Five shortlisted companies could not be checked:** Danaos, Global Ship Lease, Photronics, Primerica and Wix lack the filed growth or
  the five-year average.
- **I knew the shortlist when I chose this check.** It is a test of my estimates, not evidence about returns.

No page, view or shortlist rule changed. Nothing here shows which set of numbers is better. The first plan to test
that, [ADR-514](../adr/ADR-514-forward-test-of-business-estimates.md), was withdrawn.
[ADR-527](../adr/ADR-527-forward-test-of-sales-estimates.md) will test sales growth in 2028.

**To repeat it:** `docs/evidence/FINDING-437/simple_rule.py`. All 351 results are in `returns.csv` beside it.
