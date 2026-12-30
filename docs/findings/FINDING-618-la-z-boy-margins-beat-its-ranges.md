# FINDING-618: La-Z-Boy's margins usually reach its forecast range, and the page's margin mark is too easy

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** 20 quarterly results releases, 2022 to 2026 (SEC); no share price
- **Follows** the [La-Z-Boy page](../equity/LZB-2026-12-23/README.md)

**Answer: in 16 of 19 quarters the adjusted operating margin ended inside or above the range given a quarter earlier.** But two of the three misses came in the last eight quarters, and the lead over the
middle has shrunk. The check also showed that the page's mark for a broken case could hardly be reached.

## The record

The [rule](../evidence/FINDING-618/rule.md) was written before I read the older releases.

| Quarters | Below the range | Inside | Above | Median distance from the middle |
|---|---|---|---|---|
| All 19 | 3 | 6 | 10 | +0.9 points |
| Last eight | 2 | 4 | 2 | +0.3 points |

- **The last quarter of the year is always the best.** It earned between 9.4 % and 9.9 % in each of the last five years, and it beat its range in four of them.
- **The two recent misses were both first quarters,** the slow summer season: 4.8 % in 2025 and 3.9 % in 2026.

## What it means for the page

- **The range for this quarter is believable.** It is 4.0 % to 5.5 %. The usual distance puts the result near 5.1 %.
- **The mark of 4.5 % for the year is too easy.** The first half earned 4.47 %. If this quarter earns the middle of its range, the last quarter needs only 4.3 % to pass, less than half of what it normally earns.
- **A better mark is 5 %.** That is also the operating margin the base case is built on. This quarter in the middle of its range means the last quarter needs 6.2 %. A year that ends below 5 % would then say
  that the business earns less than the page assumes.
- **A usual last quarter would lift the year to about 6 %.** That would support the assumption, but one-off tariff refunds are part of this year's margin and cannot be separated.

No input changes. I add the new mark to the page and leave the old one in place.

## Limits

- One company. The first seven quarters fall in the furniture boom after the pandemic and its end, when margins were higher and the ranges more careful.
- Adjusted margins leave out plant closures and other costs the company calls one-off. They were 0.9 points of sales last quarter and 4.3 points the quarter before.
- I assume $560M of sales in the last quarter, slightly below last year because a division was sold.

Figures: [`margins.csv`](../evidence/FINDING-618/margins.csv). Script: [`margins.py`](../evidence/FINDING-618/margins.py).
