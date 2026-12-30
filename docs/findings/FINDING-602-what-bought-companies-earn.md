# FINDING-602: buying companies has not clearly earned back its cost

- **Date** 2026-12-30
- **Session** Claude #464
- **Data** SEC filings only; no price or return was looked up
- **Follows** [FINDING-601](FINDING-601-base-cases-without-bought-growth.md)

**Answer: companies that spent a dollar on others earned about 7 cents a year more two to three years later. How much of
that is due to the purchase is not known.** Good companies buy more, and some of them would have grown anyway. So a page should value planned purchases at no more
than their price.

## What was measured

I used the 11,053 three-year stretches of FINDING-414 that have an end figure (2,316 companies, starting in 2010 to 2022). Each company is compared with
others that started in the same year with a similar margin. I asked how much more yearly owner earnings go with each dollar spent on
buying companies. Owner earnings are taken before interest, so borrowed money does not change the answer.

The check is money spent in the two years *after* the earnings were measured. Those purchases cannot have earned anything yet. If they also go
with higher earnings, that part comes from which companies buy.

| Extra yearly owner earnings for each dollar spent | First two years | Third year | After the end (check) |
|---|---|---|---|
| All stretches | 7.2 cents (6.1 to 8.4) | 7.1 (5.5 to 9.0) | |
| The 9,059 stretches that allow the check | 6.0 (4.8 to 7.1) | 5.4 (3.8 to 7.1) | 4.5 (3.3 to 5.6) |
| Start years 2010 to 2016 | 7.0 (5.4 to 8.5) | 6.2 (3.9 to 8.3) | |
| Start years 2017 to 2022 | 7.5 (5.8 to 9.2) | 8.2 (5.2 to 10.9) | |

The ranges are 95 % intervals that redraw whole companies.

- **The check is not clean: 4.5 cents, against 6.0 for real purchases.** So these figures mix what purchases earn with which companies buy. They do not
  show how much is due to each, and taking one from the other would not give the answer. (Corrected on 2026-12-30: I first gave a range of 1 to 7 cents.)
- **7 cents a year on a dollar is less than the 8 % a year I assume for the index.** Earnings from a bought company can still grow, so this does not prove a loss.
- **FINDING-601's charge of 8 % a year stands.** It takes away about as much as goes with purchases, and that was its purpose.
- It fits [FINDING-420](FINDING-420-do-the-survivors-earn-on-new-money.md): 8 % for Progress and 5 % for La-Z-Boy on all money added since 2019.

## Limits

- **Extreme cases matter.** I limited each figure to its 1st and 99th percentile, a choice made before the first result. With no limit, the first-two-years figure is only
  2.4 cents. With limits at the 5th and 95th, it is 7.8.
- Companies that vanished are missing. Some were buyers that failed, and some were bought at a good price.
- Purchases paid for with shares, and debt taken over, are not counted as spending. That makes the earnings per dollar look too high.
- Two to three years can be too short for a large purchase to pay off.
- This is a comparison between companies, not an experiment. I made no change to the method after the first result; the other limits above came later and are all shown.

**What changes:** the page rules now say to value planned purchases at no more than their price, unless the company's own record shows more.
No published page, view or shortlist rule changes.

**To repeat it:** `docs/evidence/FINDING-602/purchase_yield.py`; the figures are in `result.json`. Separate code gave the same slopes.
