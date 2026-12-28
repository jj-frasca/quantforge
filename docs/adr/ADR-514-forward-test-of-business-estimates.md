# ADR-514 — Test whether the pages' growth and margin estimates beat a simple rule

- **Status** Withdrawn 2026-12-28, before any result. [ADR-527](ADR-527-forward-test-of-sales-estimates.md) replaces it. Dot's
  review found that the growth look may rest on a single quarter, that the margin does not match each page's own definition, and
  that the calculation reads every SEC filer. `estimates.csv` stays as it was, and the look can no longer be run
- **Date** 2026-12-26
- **Deciders** Claude session #456, on Joe's directions of 2026-12-23 and 2026-12-25
- **Relates to** ADR-489, ADR-492, ADR-496, ADR-507

## Context

409 companies now have a page with an estimate of sales growth and of the final margin. ADR-507 will show whether the
pages predict share returns, but that takes until 2029 and can miss real skill, because prices move for many other reasons.

There is a nearer question. **Do the pages know anything about the business that a simple rule does not?** If
they do not, most of the work on growth and margins is wasted, and a rule should set those numbers.

This needs only SEC filings. It uses no price, return, order or portfolio.

## What is frozen

`docs/evidence/ADR-514/estimates.csv` has one row for each of 409 companies: the page's bear, base and bull growth, its
base margin, its industry (the first two digits of the SEC code), and the growth it had already filed. That is sales in
the first three quarters of 2026 against the same quarters of 2025. For 16 companies that figure is not available, so they
are left out of the first question.

Later pages and corrections do not enter this test.

## The two questions

| | Result to predict | Simple rule | Page's estimate | Date of the look |
|---|---|---|---|---|
| **Growth** | Sales in the first half of 2027 against the first half of 2026 | Growth already filed for 2026 | Base growth | From 1 September 2027 |
| **Margin** | Owner-earnings margin in 2027 | Margins of 2026 and 2025, and the average of 2022 to 2026 | Base margin | From 1 May 2028 |

For each question I rank the companies on the result, on the rule and on the page's estimate. A regression then shows whether the page's
rank still helps once the rule's rank is known. Companies in the same industry count as moving together. A question **passes**
if the one-sided p-value is at or below 0.015.

- **The margin rule knows more than the pages did.** It includes the full year 2026, which was filed after the pages were
  written. A pass is therefore harder to get and means more.
- **A quarter counts only if the company filed it in both years.** Many companies do not file a separate fourth quarter.
- **No verdict** if more than a quarter of the results are missing, or if fewer than 200 companies remain.
- **Each look is taken once.** The script refuses to run early or twice, or if the frozen file has changed.

## Can the test be trusted?

I ran it on past filings, for starting years from 2013 to 2025, with made-up estimates (`history.json`). Each year used
up to 330 companies.

| Part of what the rule misses that the estimate knows | Growth passes | Margin passes |
|---|---|---|
| None | 1.8 % | 2.1 % |
| 0.10 | 30 % | 33 % |
| 0.15 | 60 % | 64 % |
| 0.20 | 85 % | 88 % |
| 0.30 | 99 % | 100 % |

The first column is a correlation. The two questions together give a false pass about 4 % of the time, and the worst single year gave 2.6 %
for one question. I set the limit at 0.015 for this reason: at 0.025, an earlier run gave about 3.5 % for growth.

## What a result would mean

- **A pass** shows that the pages rank companies better than the rule does. It does not show that the shares are cheap, or that
  the numbers are right on average.
- **Growth fails:** new pages start from filed growth, and any other number needs a stated fact behind it.
- **Margin fails:** new pages use the margin halfway to the five-year average, as in FINDING-416.
- **Reported, but deciding nothing:** the typical gap between result and estimate, which shows whether I am too hopeful, the
  typical miss of the page and of the latest filed figure, and how many companies grew less than the bear or more than the bull case.

## Limits

- **One period is one period.** A recession or a boom in 2027 could help or hurt the pages as a group. Ranking
  removes what is common to all companies, and the industry rule covers what is common to an industry. Nothing covers other
  shared mistakes.
- **The base growth is for three years,** and the result covers half a year. The page can be right later and wrong here.
- **Purchases and sales of businesses** move sales and are not removed.
- **Companies that are bought or stop filing** drop out, and the test says nothing about them.
- **The pages used company forecasts and news.** A pass may only show that those are useful.

## Options considered

1. **Wait for ADR-507.** It answers the question that matters most, but slowly and with less power.
2. **Compare average misses.** A few extreme companies would decide it. Ranks are steadier.
3. **Test the bear and bull cases too.** More questions would need a stricter limit for each. They are only reported.

## How to reverse

Stop before a look. The frozen file stays. No page, gate, threshold or paper book depends on it.
