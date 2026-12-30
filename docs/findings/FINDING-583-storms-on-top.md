# FINDING-583: catastrophe bonds added to US shares, but today's pay looks too low

- **Date** 2026-12-30
- **Session** Claude #463
- **Protocol** [ADR-584](../adr/ADR-584-storms-on-top.md), frozen in `981b09519` before any result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-583/result.json), for November 2013 to October 2026, run once. I read the reviewer's notes in a separate step first; there was no objection.

**Answer: supported, only just, and not a lead.** With half of the money in a catastrophe bond fund, and futures bringing shares back to 100 %, the account earned 2.2 points a year more than US shares alone. At the pay of late 2026 I would not expect that to repeat.

| | Result | Needed |
|---|---|---|
| Gain a year over US shares, after costs | **+2.2 points** | above zero |
| P-value of the gain | 0.003 | 0.05 |
| Return for each unit of risk (Sharpe ratio) | 0.91, shares alone 0.81 | higher |
| P-value of that difference | **0.047** | 0.05 |
| First half, to April 2020 | +1.3 points | above zero |
| Second half | +3.2 points | above zero |
| P-value for a lead, with all 229 ideas counted | 0.047 | 0.0002 |
| Worst fall | **−29.4 %**, shares alone −24.8 % | |

- **It passed by a hair.** One different storm season could have turned the answer.
- **It did not make falls milder.** In September 2022 Hurricane Ian hit while shares fell 9.3 %, and the fund cost the account another 6 points. Storms and share prices are not linked, but they can strike together.
- **The good years came after the bad one.** 2023 to October 2026 gave 19 of the 29 points of the whole span. Pay had risen after Ian.

## What it would pay today

| Points a year | 27 November 2026 |
|---|---|
| Pay above the safe collateral | 4.25 |
| Expected storm losses | −2.56 |
| Fee of the exchange-traded fund (ILS) | −1.58 |
| Borrowing cost of the share futures | −0.50 |
| **Expected gain on the money in the fund** | **−0.4** |

The first two figures are from Plenum, as [reported by Artemis](https://www.artemis.bm/news/cat-bond-risk-spreads-fall-further-in-november-but-increased-slightly-in-last-week-plenum/). The fee is from the [fund's launch](https://www.businesswire.com/news/home/20250401707355/en/Brookmont-Capital-Management-Launches-First-U.S.-Listed-Catastrophe-Bond-ETF-NYSE-ILS).
I told the reviewer this before the run.

**So this is something to watch, not to hold.** Pay less expected losses must be above about 2.1 points just to cover the fee and the futures. With half of the money in the fund, one extra point a year for the account needs about 4.1. It is now 1.7. Pay usually rises after a costly storm season. This is arithmetic on published figures, not a tested rule.

## What could make the result too good

- It is one fund, and it survived. Funds that hold private contracts with insurers did much worse.
- No disaster larger than those of 2017 and 2022 is in these 13 years.
- Income tax would take much of the gain outside a retirement account.
- The fund's expected losses come from storm models. Plenum's figure is the highest in its data since 2010.

I recalculated the gain, both halves, both ratios and both worst falls with separate code, and got the same figures. A different way of drawing p-values gave 0.001 and 0.028.

This fund's history will not be used for another try with other sizes, dates or a rule on pay. No order follows.

## How much of the ETF earns the catastrophe spread?

**The fee checks out, but the whole fund did not earn the insurance
spread.** Brookmont's [September 30 schedule, pages 7–8](https://ilsetf.com/hubfs/ILS%20ETF%20Fund%20Documents/Brookmont%20Catastrophic%20Bond%20ETF%20SOI%209.30.2026.pdf?hsLang=en#page=7)
shows $98,034,769 of insurance-linked securities against $114,629,838
of net assets, or 85.52%. Treasury bills made up 3.47%, a Treasury note
due in 2028 another 9.57%, and other net assets 1.44%. The insurance
weight was 95.53% at June 30. Neither date establishes November holdings.

The [prospectus fee table](https://www.sec.gov/Archives/edgar/data/1771146/000177114626000850/ck0001771146-20260428.htm)
shows 2.65% gross less 1.07% waived. The [June semiannual report](https://www.sec.gov/Archives/edgar/data/1771146/000199937126020092/ils-ncsrs_063026.htm)
shows actual annualized expenses of 1.68% gross and 1.58% net. The
adviser waived $30,040 of $494,725. The contractual cap runs through
April 30, 2027, subject to exclusions including brokerage and interest.
The gross prospectus figure does not predict the next year's charge.

For a sensitivity check, assume September's insurance allocation earns
November's market spread less modeled losses and everything else, including
collateral, earns bills. Apply expenses and incremental financing to the
full amount allocated to the fund. In percentage points per year,

    0.8552 × (4.25 − 2.56) − 1.58 − 0.50 ≈ −0.63

At the registered half weight that is **−0.32 account points**. The
insurance spread after expected losses would have to reach 2.43 points
to break even, or 4.77 to add one point to the account. The full-exposure
example above gives lower hurdles because it applies the spread to every
dollar.

These dates and risk pools differ. The Treasury note also bears duration
risk. A fund-specific estimate needs same-date holdings, spreads, modeled
losses and collateral returns. This arithmetic leaves the Stone Ridge test
and its embedded expenses untouched.

## How much cash would the September 2022 reset take?

**30 December 2026 · Funding check using the rounded figures above**

The account can keep the same targets and still need to sell both holdings.
The [score's changes count](../../backend/app/research/lab/bonds_on_top.py)
compares successive target weights. The [fund rule](../../backend/app/research/lab/storms_on_top.py)
sets every weight to one half. A zero count tells us nothing about dollars
traded to restore those weights.

Take opening wealth as 100%, split equally between shares and the fund,
with the remaining share exposure supplied by futures. Assume distributions
are reinvested, there is no spare cash and all trades settle together at
month-end. Let c be that month's bill return plus 0.50% divided by 12.
The published share return m was about −9.3% and the extra account return
g about −6%. Since g is half the fund return less half the financing
rate, the implied fund return is 2g + c.

Closing wealth is about 84.70% of opening wealth. Each funded holding
must end at 42.35% to start the next month at its target.

| Holding | Before reset | Sale needed |
| --- | ---: | ---: |
| Shares | 45.35% | 3.00% |
| Fund | 44.00% + c/2 | 1.65% + c/2 |
| Combined | 89.35% + c/2 | 4.65% + c/2 |

The proceeds offset the modeled futures cash loss of (c − m)/2. There is
no second financing charge or additional investment loss in these sales.
The registered calculation includes the fund's internal expenses and the
financing allowance. It does not separately price these account trades.

This is a close-to-close reconciliation using rounded inputs. It cannot
establish actual sales, daily margin calls or the largest cash shortfall.
Before treating the result as executable, match the times of futures
settlements to available collateral and the payment dates of fund
redemptions. A cash reserve would also change the exposure or financing.
The original score and decision stand.
