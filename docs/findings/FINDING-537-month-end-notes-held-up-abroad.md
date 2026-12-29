# FINDING-537: notes at the month's end held up in other countries

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-544](../adr/ADR-544-month-end-abroad.md), frozen in `024148f0e` before any month-end return of these countries was computed here
- **Results** [result.json](../evidence/FINDING-537/result.json), run once from January 1990 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: it held up, but it is not a lead.** Ten-year government notes of the UK, Germany, Japan and Canada, held on top of US shares for each month's last five trading days, earned 1.6 points a year more than
shares alone, after costs.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +1.6 points | |
| p-value, more return | 0.001 | 0.05 |
| p-value, more return for the risk | **0.006** | 0.05 |
| First half, to May 2008 | +1.4 points | above zero |
| Second half | +1.7 points | above zero |
| Countries that gained by themselves | 4 of 4 | 3 |
| More than the same average amount held on all days | +0.8 points | above zero |

| Country | Last five days, after costs | Held all the time, before costs |
|---|---|---|
| Canada | +3.4 points | +3.5 points |
| UK | +1.6 points | +3.1 points |
| Germany | +0.5 points | +3.0 points |
| Japan | +0.3 points | +2.6 points |

## Why this is not a lead

- **Canada carries much of it.** In Canada, a quarter of the days earned almost as much as all of them. In Germany and Japan the last five days did about as well as other days before costs. The cause may be real mainly where index funds matter most, but I
  did not predict that, so it is only a guess.
- **It has faded.** The gain has been 0.2 points a year since 2019 and -0.5 since 2021.
- **The bar for all ideas is far off.** With 177 ideas tried, a lead needs a p-value near 0.0003.
- **These are yields from fitted curves, not prices that somebody paid.** A gain within a few days is more easily an artefact than one over years.
- **Costs decide.** At 0.05 % a trade instead of 0.02 %, the gain would be about 0.8 points a year. At 0.1 %, it would be about -0.4.

I recomputed the gain, the halves, each country and the return per unit of risk from the yield table with separate code and got the same.

These yields will not be used for another try. Real futures prices or years that have not happened yet are the only fair next tests.
The count is now 177 ideas in 217 settings, with no lead.
