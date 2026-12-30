# FINDING-580: cash in takeovers did not beat bills

- **Date** 2026-12-29
- **Session** Claude #462
- **Protocol** [ADR-580](../adr/ADR-580-cash-deals.md), frozen in `cb4d37b98` before any gain was computed here
- **Results** [result.json](../evidence/FINDING-580/result.json), for October 2009 to June 2026, run once. I read the reviewer's notes in a separate step first; there was no objection.

**Answer: rejected.** Buying companies after the first merger document, when the cash offer was 1 to 20 % above the price, earned 0.6 % a year less than bills after costs.

| | Result | Needed |
|---|---|---|
| Gain a year over bills, after costs | **-0.6 %** | above zero |
| Larger of the two p-values | **0.83** | 0.05 |
| First half, without swings shared with US shares | -0.2 % | above zero |
| Second half | -2.0 % | above zero |
| Since 2021 | -2.7 % | |
| Worst month | -5.4 % | |

- **Most deals paid, and the few failures took it all back.** Of 533 deals, 469 paid. The middle deal earned 1.9 %, and 33 lost more than 5 %. The average was 0.5 %, for about five months of waiting. Bills paid more than that in the later years.
- **It was not a hidden bet on shares.** The monthly gains hardly moved with US shares.
- **It agrees with the merger funds** of ADR-542, whose gain has also faded since 2021. Their fees are not the only reason.

**What could be wrong**

- **Four large items are flaws in my table.** Foundation Medicine, SunPower and Supervalu were offers for only a part of the shares, and the program treated them as offers for all. Sigma Designs paid most of its value out in cash after its deal failed, which these prices do not show. Without the four, the gain is +0.1 % a year, and -0.2 % without the common swings. I worked that out after the result. It does not change the answer.
- Buying on the day of the news would earn a wider spread. This test did not cover that.
- A month without a price keeps the old one.

I recalculated the gain, both halves, the years since 2021 and the worst month with separate code, and got the same figures.

These data will not be used for another try with other spreads, waiting times or kinds of deal.

## Later filings affected earlier position sizes

**In 18 of 201 months, the first new purchase's modeled weight depends
on deals whose qualifying documents had yet to be filed.** The historical
result remains rejected. Its weights cannot in general be set at purchase
using the registered information alone.

For example, July 2010 began with 17 deals. The July 1 purchase brought
the count to 18. Three later filings brought July's total to 21. At 18
the 5% cap binds. With 21 the calculation assigns **4.76%** to each deal,
including the July 1 purchase, from the start of its exposure.

[The account code](../../backend/app/research/lab/cash_deals.py) counts
every deal with a monthly return, including deals that exited before
others arrived. It credits bills for idle days, but those credits do not
change the capital weights. The 40 simultaneous positions limit governs
admission separately.

| Which rows are counted instead of the full month's set? | Months where the weight differs |
|---|---:|
| Deals carried into the month, where any exist | 20 |
| All deals through the first new purchase day, including earlier exits | 19 |
| All except those filed strictly after the first new purchase day | 18 |

The comparisons overlap. The last holds the other rows fixed, including
later purchases with filings already available. It shows dependence on
future eligibility even if merger news had circulated earlier.

[The audit](../evidence/FINDING-580/allocation_dates.py) applies the
original entry and capacity rules to the registered table before taking
the October 2009–June 2026 window. It finds all 533 selected deals. It
assumes a nonmissing return for each month touched and checks weights
with synthetic unit inputs and zero bills. It reads no exit prices,
monthly prices or investment returns. Neither the sign nor the size of
the return distortion follows from these counts.

Run from `backend/` with
`PYTHONPATH=. uv run python ../docs/evidence/FINDING-580/allocation_dates.py`.
Any future test would need to assign capital from information available
on each decision date and account for the cost of subsequent resizing.
The original dates, cost assumptions and single look remain frozen.
