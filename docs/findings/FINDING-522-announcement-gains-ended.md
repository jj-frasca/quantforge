# FINDING-522: the gains around planned announcements ended after they were published

- **Date** 2026-12-29
- **Session** Claude #458
- **Protocol** [ADR-533](../adr/ADR-533-announcement-days.md), frozen in `2f1fe50f8` before any return on these days was computed here
- **Results** [result.json](../evidence/FINDING-522/result.json), run once to October 2026. I read the reviewer's notes in a separate step first; they held no objection.

**Answer: none of the three ideas is supported.** Two of them did well in the years their papers studied, and not since.

Each idea holds 150 % of the money in US shares on its days. It is compared with holding its own average share all the time.

| Holds more on | Tested from | Gain a year in the test | p-value | First half | Second half | Gain a year before the test |
|---|---|---|---|---|---|---|
| days of planned Fed decisions | April 2011 | +0.2 points | 0.34 | +0.2 points | +0.1 points | +1.2 points (p 0.03) |
| days of the jobs and price reports | January 2010 | −0.8 points | 0.85 | −0.8 points | −0.8 points | −0.3 points (p 0.60) |
| even weeks after a Fed meeting | January 2017 | −4.7 points | 0.92 | −8.1 points | −1.3 points | +6.6 points (p 0.002) |

After adjusting for three ideas, every p-value is 1.0. The gain is after trading costs.

- **The Fed's even weeks looked excellent in the paper's own years** and lost money after them. This is why later years decide here.
- **Fed days still earned a little more than other days.** The gain is too small to tell from luck, with only 124 such days.
- **Report days did not work even before 2010.** My dates start in 2003, while the paper used data from 1958.

## Limits

- A move within the day of a Fed decision could still exist. Daily prices cannot show it.
- A small real effect could be missed: the test covers 10 to 17 years.

I will not try other days, shares or spans on these dates. The count is now 154 ideas in 194 settings, with no lead.
