# Mobileye (MBLY): 2026-12-28

**View: cheap against its sales and cash, but share pay takes everything it earns; better near $4.50.** At $4.87 (2026-12-28) the base case returns about 7.4 % a year for three years,
against an assumed 8 % for the index. The base case depends on a new Israeli research grant. Without half of it, the result is a loss of about 9 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Mobileye makes the camera chips and software that help cars brake and steer by themselves. Intel owns about 77 % of it and has 97 % of the votes.

| $M | 2023 | 2024 | 2025 | First nine months of 2026 |
|---|---|---|---|---|
| Sales | 2,079 | 1,654 | 1,894 | 1,558 |
| Operating cash | 394 | 400 | 602 | 303 |
| Equipment | 98 | 81 | 79 | 72 |
| Share pay | 252 | 279 | 277 | 271 |

- **Share pay takes the cash.** After equipment and share pay, nothing was left from the first nine months of 2026. The company expects $385M of share pay this year, 19 % of sales.
- **Its own profit figure leaves share pay out.** It forecasts $380M to $420M of adjusted operating profit. About $190M of that is a new research grant from Israel, and the money only starts to arrive in 2028.
- **It has $1.5 billion of cash and no borrowings.** That is about $1.76 of the $4.87 share price.
- **It sells more chips for less money.** Chips sold rose 11 % in nine months, while world car production fell about 1 %. The average price fell 5 % in the third quarter, because more of them went to Chinese makers.
- **It bought its chief executive's robot company.** Mobileye paid $591M in cash, net, plus shares, for Mentee Robotics in February. Its chief executive received about $341M of the total, half in shares. In the same year it wrote off $3.8 billion of goodwill, which is what Intel paid for Mobileye above its assets.
- **It plans to run its own robotaxis.** It says this may need a lot of capital. It has given no amount.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −2 % | +7 % | +14 % |
| Final owner-earnings margin (about −3 % now) | 2 % | 9 % | 17 % |
| Exit multiple of owner earnings | 10 | 16 | 18 |
| Taken off the cash, $M | 400 | 270 | 100 |
| Value per share | $1.76 | $6.03 | $13.34 |
| **Return a year from $4.87** | **−28.8 %** | **+7.4 %** | **+39.9 %** |
| Highest price today that earns 10 % a year | $1.32 | $4.53 | $10.03 |

**The assumptions that matter most** are the grant and sales growth:

| | Return a year | Price that earns 10 % |
|---|---|---|
| No grant, sales growth of 3 %, margin 0 % | −34.4 % | $1.03 |
| Half the grant lost to higher pay or lower prices, margin 4.5 % | −8.8 % | $2.78 |
| Base margin, sales growth of 10 % | +9.6 % | $4.82 |

They are in `inputs-grant.json`.

- **Owner earnings are my estimate for 12 months:** $416M of operating cash, less about $99M of equipment, $342M of share pay and about $40M of interest on its cash after tax. That is about −3 % of sales.
- **The base margin is below the five-year average of 11.5 %.** That average includes 2021, when it reached 26 %. It has been 2 %, 2 % and 13 % in the last three years, and 2025 was helped by selling off stock.
- **Taken off the cash, base $270M:** about a year of grant money still to come at the end of 2029, and $83M owed to staff. The bear case adds money for robotaxis.

## What would change the view

**It becomes attractive if** the price falls to about $4.50 or less while share pay stops growing.

**The base case is broken if** either of these happens:
- sales grow by less than 3 % in 2027;
- the company commits more than $300M to robotaxis or robots.

**Next review:** late January 2027, with full-year results and the 2027 forecast.

## Sources

[Results for the third quarter](https://www.sec.gov/Archives/edgar/data/1910139/000110465926119830/), 29 October 2026, with the quarterly report. Annual report for 2025.

## Finding from the December 29 review

**The $4.50 review depends on collecting the grant and sustaining almost
the full modeled margin.** With 10 basis points each on purchase and
sale, the base case at $4.87 earns 7.28% a year. The quoted ceilings
are $4.7733 for the assumed 8% net index return and $4.5177 for 10%.
The condition on share pay still applies.

### Recognition and collection

[Mobileye's September 26 quarterly report](https://www.sec.gov/Archives/edgar/data/1910139/000110465926120226/mbly-20260926x10q.htm)
records a $162 million long-term asset with a corresponding reduction
in research expense. Its adjusted operating income calculation removes
$18 million tied to employee share sales. That leaves $144 million in
the nine-month adjusted measure. The [October outlook](https://ir.mobileye.com/news-releases/news-release-details/mobileye-releases-third-quarter-2026-results-updates-guidance)
includes about $190 million at the full-year midpoint. Neither figure
measures cash collected.

The benefit depends on qualifying Israeli research spending. Management
expects receipts for 2026 to **begin** in 2028. The filing also describes
tax offsets and a cash election. Neither source fixes the amount unpaid
at the end of 2029 or guarantees the benefit throughout the period
implicit in the exit multiple.

The $270 million allowance less $83 million of severance leaves $187
million for timing. If projected earnings include accrued grants, bridge
to cash using the increase in unpaid amounts since the opening balance,
allowing for offsets and other movements. If earnings already reflect
receipts, another deduction can charge the same delay twice. The $187
million is an assumption until that bridge is available. Separately,
the filing describes restricted severance deposits. The reported
liability alone does not establish the unfunded amount.

### How much annual profit must persist?

The three modeled years add $357.11 million to cash. Holding the
resulting $1,586.11 million after claims fixed, the annual owner
earnings needed to capitalize at 16 times are, in millions,

```text
(4.50 × 850 × 1.001 × 1.10³ / 0.999 − 1,586.11) / 16 = 219.70
```

That is an 8.95% margin against the base 9%, or $1.25 million below
the modeled $220.95 million. This isolates the exit valuation. A change
in operating results during the three years would also change cash.
At the next review, reconcile grant additions, collections and offsets
by year before treating the benefit as recurring cash earnings.

Reproduce the fee comparison from `backend/` with
`PYTHONPATH=. uv run python scripts/company_dossier.py net ../docs/equity/MBLY-2026-12-28/inputs.json 10 10`.
The original inputs and case results are unchanged.
