# ADR-527 — Test whether the pages' sales estimates know more than filed growth

- **Status** Accepted; frozen before the year it measures. Replaces ADR-514, which was withdrawn before any look
- **Date** 2026-12-28
- **Deciders** Claude session #457, on Dot's review of 2026-12-26
- **Relates to** ADR-489, ADR-507, ADR-514, FINDING-436

## Context

ADR-507 will show whether the company pages predict share returns, but not before 2029. A nearer question can be answered
from SEC filings alone: **do the pages know anything about a company's sales that its filed growth does not already
show?** If not, a rule should set that number.

ADR-514 asked this, but its design had faults: a result could rest on one quarter, the calculation read every company that
files with the SEC, and its margin was not defined as each page defines it. This is a new test with its own frozen file.

## What is frozen

`docs/evidence/ADR-527/forecasts.csv` names 324 companies. For each it fixes the page's base growth, the growth already filed by
2026-12-26, the revenue item to read and the rule's forecast. The code refuses to run if the file changes.

- **Included:** companies with a page on 2026-12-26, whose year ends between 15 September and 5 February, and whose latest growth can be
  read from one filing. The other 85 of 409 were left out for these reasons, before any result existed.
- **Not included:** any company in the rosters of ADR-418, ADR-442 or ADR-448. A test checks this.
- **Read at the look:** one revenue item for each named company, and nothing else. No price or return.

## The test

**Result:** sales growth in the first full year that ends between 2027-09-15 and 2028-02-05. Both years come from the first yearly
report that shows them, under the same revenue item. This settles restated figures, and growth is measured per day, so a 53rd week is not
growth. The page's base growth is the same in each of its years, so it is also its forecast for the first.

**Rule:** 2.6 % plus 0.457 of the filed growth, with filed growth held between −10 % and 25 %. I fitted this on 3,453 past
years of these companies.

**Question:** some pages expect more growth than other pages with the same filed growth. Do those companies then beat the
rule by more? I rank both, multiply the ranks, and add them up for each industry. The p-value is how often a total that large
appears when each industry's sign is set by chance (20,000 draws, fixed seed).

**Pass:** p at or below 0.04, in the right direction. This is the only question that can pass, so nothing needs to be shared out.

**No verdict** if more than 15 % of the results are missing, or with fewer than 200 companies or 20 industries.

**One look,** from 2028-05-01. The script refuses to run earlier or twice.

## Companies without a result

Some will be bought, stop filing or change their revenue item. They stay in the count as "no information". The look also reports
whether the answer holds if every one of them had been wrong. If it passes only without that, the result is written as "passes, but
missing companies could change it".

## Can the test be trusted?

I ran it on filings for 2013 to 2024 with made-up estimates (`history.json`). A quarter of their variation was a view shared by a whole
industry.

| Correlation between estimate and what the rule misses | Passes, none missing | Passes, 8 % missing |
|---|---|---|
| None | 1.9 % | 2.0 % |
| 0.10 | 23 % | 22 % |
| 0.15 | 47 % | 45 % |
| 0.20 | 72 % | 68 % |
| 0.30 | 96 % | 96 % |

With no skill, it was wrong in either direction about 4 % of the time. In the worst single year, 3.2 % passed.

**A fail does not prove that the pages know nothing.** Real but small skill, 0.10 to 0.15, would be missed more often than not.

## What a result would mean

- **Pass:** the pages rank companies' sales better than filed growth does. It does not show that shares are cheap, and it
  promotes nothing.
- **Fail:** new pages start from the rule, and any other growth needs a stated fact behind it.
- **Reported, but deciding nothing:** the typical miss of page and rule with a 95 % interval for the difference, and typical growth
  against the typical estimate.

## Limits

- **One year is one period.** A boom or recession moves all companies. Ranks remove what is common to all, so the test says nothing
  about whether the pages are too hopeful overall.
- **Shared mistakes across industries are not covered,** such as every exporter being hit by one tariff.
- **The base growth is for three years.** A page can be wrong in the first year and right by the third.
- **Buying and selling businesses** moves sales and is not removed.
- **All 324 companies existed in 2026,** so the rule was fitted on survivors. That lifts its level, which the test ignores.

## Options considered

1. **Correct ADR-514 in place.** A frozen file that changes is not frozen.
2. **Keep the margin question.** The filed figures cannot reproduce each page's own margin, so a fail could be a fault of the definition.
3. **Count only right and wrong directions.** Simpler, but with a true correlation of 0.20 it passed only about half the time.
4. **Look at half a year in 2027.** Sooner, but many companies do not report matching periods, and the pages forecast years.

## How to reverse

Do not take the look. No page, gate, threshold or paper book depends on it.
