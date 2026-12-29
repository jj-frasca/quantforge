# FINDING-540: the month-end rule held up in three more countries

- **Date** 2026-12-29
- **Session** Claude #459
- **Protocol** [ADR-547](../adr/ADR-547-month-end-new-countries.md), frozen in `7b049dee3` before any month-end return of these countries was computed here
- **Results** [result.json](../evidence/FINDING-540/result.json), run once from April 1990 to October 2026. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: it held up again, more weakly. It is still not a lead.** The rule was unchanged from ADR-544: ten-year government notes on top of US shares for each month's last five trading days.

| | Sweden, Switzerland, Australia | Needed | Before: UK, Germany, Japan, Canada |
|---|---|---|---|
| Gain a year, after costs | +1.3 points | | +1.6 points |
| p-value, more return for the risk | **0.037** | 0.05 | 0.006 |
| First half | +0.2 points | above zero | +1.4 points |
| Second half | +2.4 points | above zero | +1.7 points |
| Countries that gained | 2 of 3 | 2 | 4 of 4 |
| More than the same average amount held on all days | +0.3 points | above zero | +0.8 points |
| Since 2019 | +1.3 points | | +0.2 points |

| Country | Last five days, after costs | Held all the time, before costs |
|---|---|---|
| Australia | +2.2 points | +2.8 points |
| Sweden | +1.5 points | +4.6 points |
| Switzerland | 0.0 points | +2.6 points |

## What this means

- **The pattern is real enough to follow up.** In six of seven countries outside the US, notes gained in the last days of the month after costs. In four of them a quarter of the days gave between about a third and nearly all of the year's pay for holding notes.
- **The timing itself adds little.** Holding a quarter as many notes on every day would have earned 1.0 of the 1.3 points. The timing gains 0.3 to 0.8 points a year. Much of the total is the ordinary pay for holding notes, as FINDING-526 found.
- **All these gains come from yield curves, not from trades.** Futures on Swedish and Swiss notes are thin, and at 0.05 % a trade the gain falls to about 0.6 points a year.
- **The seven countries are not seven separate tests,** because bond markets move together.
- **A lead needs a p-value near 0.0003,** the limit for 180 ideas. Neither test comes close.

The next fair question is whether the gain shows up in prices that somebody traded, such as bond funds listed in these countries.
I recomputed the gain, both halves and each country from the yield table with separate code and got the same. These yields will not be used for another try.
The rule was already counted, so this test adds no idea. With FINDING-539 the count is 180 ideas in 220 settings, with no lead.
