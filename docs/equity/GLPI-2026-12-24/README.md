# Gaming and Leisure Properties (GLPI): 2026-12-24

**View: a fair price for a real risk; worth watching closely, better near $31.** At $37.71 (2026-12-24) the base case returns about +11.6 % a year for three years, against an assumed 8 % for the index.
Most of that is the dividend of 8.7 %. The price is low because Bally's, which pays about a fifth of the rent, says it may not be able to carry on. If Bally's rent falls by half, the return is between −4.9 % and +3.9 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

GLPI owns the land and buildings of casinos in 21 states and rents them to the companies that run them. Tenants pay the upkeep, tax and insurance. It is a property trust, so it pays almost no income tax.

| $M | 2023 | 2024 | 2025 |
|---|---|---|---|
| Revenue | 1,440 | 1,532 | 1,595 |
| Operating profit | 1,069 | 1,131 | 1,201 |
| Net income | 734 | 785 | 825 |
| Cash from operations | 1,009 | 1,073 | 1,129 |

- **Cash earnings are growing.** By its own measure they rose 7 % a share last quarter, to $1.04. It expects $4.11 to $4.12 for 2026, so the price is about nine times that.
- **PENN pays about 55 % of the cash rent.** On its three main leases it earns 1.70 to 2.12 times what it pays.
- **Bally's pays 19.4 %.** Its two main leases earn 1.98 and 2.13 times their rent, so those casinos can afford it. The parent company is the problem.
- **Bally's has a cash problem.** In November it repeated that there is "substantial doubt" it can carry on. Its lenders have waived one limit on debt until spring 2027, with conditions.
- **A rescue loan is promised but not paid.** Two lenders have agreed to lend Bally's $500M. The promise ends on December 31, 2026, or on February 15, 2027 in some circumstances.
- **GLPI is also paying for Bally's new casino in Chicago.** It had spent $641M of $940M by September, and has since agreed to add $60M. The casino should open in the first half of 2027.
- **Borrowing costs more now.** In December it sold $600M of five-year notes at 6.25 %. In March it paid 5.625 % for ten years.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of rent a year | −1 % | +1.2 % | +1.8 % |
| Owner earnings margin (96.5 % today) | 94 % | 95.5 % | 96.5 % |
| Claims ahead of shareholders, $M | 300 | 100 | 50 |
| Price ÷ owner earnings at the end | 10 | 12 | 14 |
| Value per share | $35 | $52 | $66 |
| **Return a year from $37.71** | **−2.2 %** | **+11.6 %** | **+20.6 %** |
| Highest price today that earns 10 % a year | $26.50 | $39 | $50 |

**The trend most likely to break the base case** is that Bally's goes bankrupt and its rent falls by about half. GLPI also pays to finish Chicago. All rent together falls 2 % a year:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Bally's rent halves, exit multiple 10 | −4.9 % | $24 |
| Bally's rent halves, exit multiple 12 | +3.9 % | $32 |
| Base business, exit multiple 10 | +3.0 % | $31 |

They are in `inputs-ballys.json`, written before either file was run.

- **I added a harsher case after seeing those results.** It is in `inputs-both.json`: Bally's rent halves, PENN's falls by about 6 %, and the exit multiple is 10. It returns −8.5 % a year.
- **The base case does not need a higher price for casinos.** Today's multiple is about 11.8, and the base case ends at 12. It beats the index only if the final multiple is above 11.6.
- **Interest rates matter most.** The ten-year US rate rose from about 4 % in February to 5 % now. GLPI says buyers now want about 0.75 points more rent for each dollar they pay. One point on the final multiple is worth about $5.50 a share, 15 % of today's price.
- **The cases cover the rent it collects now.** They count neither the rent nor the cost of the building work it has still to pay for.
- **`margins.json` shows 67 % for 2025** and an average of 79 %. It takes off the cost of new casinos as if it were upkeep. It also cuts a fifth from the interest it adds back, for a tax saving that a property trust does not get. My figure takes off office costs and shares given to staff. So the +6.8 % that the [shortlist](../SHORTLIST.md) gives for a margin nearer the average is too low for this company.

## Compared with a similar company

Both rent out buildings on long leases, and their tenants pay the running costs.

| | GLPI | [NNN REIT](../NNN-2026-12-24/README.md) |
|---|---|---|
| Price ÷ owner earnings today, cash and debt counted | about 12 | about 15 |
| Dividend as a share of the price | 8.7 % | 6.0 % |
| Largest tenant | PENN, about 55 % | 7-Eleven, 4.1 % |
| Interest on its newest notes | 6.25 % for five years | 5.8 % for ten years |
| Base case return a year | +11.6 % | +6.5 % |
| If the main risk happens, at the lower multiple | −4.9 % | −8.9 % |

**GLPI pays more for its risk.** NNN's rent is far better spread, but its price leaves less room for higher interest rates.

## What would change the view

**It becomes attractive if** Bally's receives its loan and opens Chicago while the price is still below about $39. A price near $31 would also do, because the base business would then earn 10 % even at the lower multiple.

**The base case is broken if** any of these happens:
- Bally's misses a rent payment, goes bankrupt or asks to drop a lease;
- PENN's lease that ends in April 2031 earns less than 1.5 times its rent;
- GLPI sells new shares near today's price to pay for building work.

**Next review:** early January 2027, to see whether Bally's loan was paid, then the 2026 results in February.

## Limits

- I found no filing after November 23 that says whether Bally's loan was paid. Its shares fell from about $9 at the end of November to $7.
- Tenants' coverage figures come from the tenants, and GLPI says it has not checked them.
- Two leases, about 27 % of the cash rent, end in April 2031. That is after these cases end, but buyers in 2029 will already be judging the new rent.
- GLPI's leases group many casinos together, so a bankrupt tenant should not be able to keep the good ones and drop the weak ones. A court could still see it differently.

## Second check

**2026-12-25:** The first version said that `margins.json` is measured after interest. That was wrong: it is measured before interest, like my figure. I corrected the sentence. No case or price changed.

## Sources

GLPI's 10-K for 2025, 10-Q to September 30, 2026, results release and call of October 29 and 30, and 8-Ks of November 23 and December 1. Bally's 10-Q of November 16, 2026, and 8-Ks of November 17 and 23.
