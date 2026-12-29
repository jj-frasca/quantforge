# FINDING-565: no lead from funds whose outside investors report large stakes

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-568](../adr/ADR-568-activists-arrive.md), frozen in `a5ed82bcd` before any return after a report was computed here
- **Results** [result.json](../evidence/FINDING-565/result.json), run once from March 2012 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: not supported.** Holding closed-end funds for 12 months after an outside investor's first report, hedged and on top of US shares, lost 0.1 points a year.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | **-0.1 points** | above zero |
| Larger p-value | **0.86** | 0.05 |
| First half | **-0.03 points** | above zero |
| Second half, from July 2019 | **-0.1 points** | above zero |
| Return for the risk (US shares alone: 0.88) | **0.84** | above 0.88 |

- **The chosen funds did better than the rest.** With the same money and hedge, they beat all allowed funds by 0.4 points a year, after costs on both sides. That difference was not tested, and it only made up for what the funds as a group lost.
- **The idea was small.** It held 6.6 funds on average and used about half of the money set aside for it.
- **Since January 2021 it gained 0.6 points a year.** That is a short stretch, chosen for the report and not for the decision.
- **The test covers only funds that still exist.** The funds that closed or merged at full value are missing, and they are where such investors succeed most. So this result does not show that following them fails. It shows no gain in the funds that survived.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
These reports will not be used for another try with other holding times, filers or sizes. A fair test would need prices and payouts of the closed funds, which I do not have.
