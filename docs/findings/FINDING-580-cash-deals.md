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
