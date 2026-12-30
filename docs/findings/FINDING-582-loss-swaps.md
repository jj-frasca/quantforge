# FINDING-582: selling funds at a loss adds about 0.1 points a year

- **Date** 2026-12-30
- **Session** Claude #463
- **Protocol** [ADR-583](../adr/ADR-583-loss-swaps.md), frozen in `c9e50575c` before the rule met real returns here
- **Results** [result.json](../evidence/FINDING-582/result.json), 80 starts from 1927 to 2006, each held for 20 years, run once. I read the reviewer's notes in a separate step first; there was no objection.

**Answer: the index fund version is supported, but it is small and not a lead. The sector version is not supported.** A saver who starts with $100,000, adds $1,000 a month and swaps an index fund whenever a purchase is 5 % down ends up with 0.10 points a year more after tax.

| Against one fund that is never swapped | Index fund | 12 sector funds | Needed |
|---|---|---|---|
| Average gain a year, after tax and costs | **+0.10 points** | **+0.23 points** | above zero, 0.5 for a lead |
| p-value | below 0.0001 | below 0.0001 | 0.05 |
| First 40 starts, last 40 starts | +0.10, +0.09 | +0.16, +0.29 | both above zero |
| Starts that came out ahead | **80 of 80** | **70 of 80** | 72 of 80 |
| Worst and best start | +0.01, +0.19 | -0.64, +0.75 | |
| More money after 20 years, on average | $21,300 | $42,500 | |
| Number of swaps in 20 years | 48 | 646 | |

- **For the index fund the gain is a tax rule, not a skill.** It never lost, because the loss saves 24 % tax now and costs 15 % later. It took about two or three swaps a year.
- **The yearly limit keeps it small.** The average saver sold $74,000 of losses, but may use only $3,000 a year, or $60,000 in 20 years. Without the monthly savings the account is smaller, so the same limit covers more of it, and the gain is 0.16 points.
- **Half of the sector gain did not come from swaps.** Twelve sector funds that were never swapped were already 0.11 points ahead, most likely because money that stays in its own sector drifts toward the winners. I did not test that. The swaps added about as much as with the index fund, for more than ten times the trades.
- **Never selling at the end** raises the index figure to 0.13 points.

**What it means for the goal**

- This is the first test here that counts taxes. A taxable account can gain about 0.1 points a year this way without a different risk. That is far from the size this project looks for.
- An idea that trades often in a taxable account has to earn more than its result before tax shows. The earlier findings leave that out.

**What could be wrong**

- The 80 starts overlap and hold only five separate periods, so the p-values look better than the evidence is. The 80 of 80 for the index fund rests on the tax rules more than on the sample.
- Today's rates and limits were applied to all years. State tax, or gains elsewhere to offset, would raise the gain. A lower tax bracket would lower it.
- The tax office has not said when two index funds are too much alike. If a swap is disallowed, its gain is gone.

I recalculated the averages, halves, worst starts and shares ahead with separate code that tracks each purchase in a list, and got the same figures.

No other limits, rates or groupings will be tried on these files. This is not tax advice, and no order follows.

## December 30 review of the final tax calculation

**The 0.10 points describe the study's simplified tax model.** The
[account](../../backend/app/research/lab/loss_swaps.py) pools all unused
losses. At liquidation, `_final_tax` deducts the pool from long-term gains
first. That can leave short-term gains taxed at 24% even when short-term
losses would offset them.

The [2025 Schedule D instructions](https://www.irs.gov/instructions/i1040sd)
carry short and long losses separately to lines 6 and 14.
[IRS Publication 550](https://www.irs.gov/publications/p550) combines
short-term carryovers with other short-term gains and losses first.

The existing [unit test](../../backend/tests/unit/test_loss_swaps.py)
`test_carried_losses_reduce_the_tax_on_the_final_sale` illustrates the
difference without market data. It sets trading and fund costs to zero
and makes no monthly contributions. A February sale loses $10,000 on
a January purchase. Assume the loss qualifies, with sufficient income
and no other gains. After the first year's $3,000 deduction, the entire
$7,000 carryover is short term. The following December the replacement
has gained $45,000 and the April refund investment has gained $360.

| Treatment at sale | Tax at the study's rates |
|---|---:|
| Frozen calculation, 15% of $38,000 plus 24% of $360 | $5,786.40 |
| Offset the $360 first, then tax the remaining $38,360 at 15% | $5,754.00 |

The frozen calculation reduces final wealth by **$32.40** in this example.
The unit test reproduces that convention. It cannot validate the tax
treatment. A separate timing issue is that the model treats 12 monthly
periods as long term. Publication 550 requires more than one year, which
calls for actual acquisition and sale dates at the boundary.

A future comparison would need dated lots and separate loss balances
for both accounts. This example cannot quantify the effect on the
historical return difference. The original result and decision stand
as recorded, with no rerun.
