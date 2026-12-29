# FINDING-562: countries without a house price boom pass the test, but only just

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-565](../adr/ADR-565-cool-houses.md), frozen in `871563461` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-562/result.json), run once from February 1976 to December 2025. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: supported by the rule fixed in advance, and not a lead.** On top of US shares, holding the countries where house prices rose least and owing those where they rose most added 0.6 points a year. I would not invest on this.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +0.6 points | above zero |
| p-value for more return | 0.045 | |
| p-value for more return for the risk | 0.033 | |
| Larger p-value | **0.045** | 0.05 |
| First half | +1.1 points | above zero |
| Second half, from January 2001 | **+0.1 points** | above zero |
| Since January 2021 | -0.2 points | |
| Return for the risk (US shares alone: 0.55) | 0.59 | above 0.55 |

**Why I do not trust it**

- **Nearly all of the gain came before 2001.** Since then it is too small to pay for anything beyond the costs assumed here.
- **It was one of four country ideas frozen on the same day.** The plan told readers to double the p-value for two of them, which gives 0.09. For all four it is 0.18.
- **It is one of 210 ideas in the ledger.** At a limit of 0.05, several should pass by chance alone.
- The house prices are today's figures. In the 1970s and 1980s, where the gain is, an investor could not have seen many of them.
- Futures did not exist for many of these countries in those years.

**What would change my mind**

A gain in years or countries this test did not use, with real prices of funds or futures, and against the S&P 500 with a bar that counts every idea tried. At the pace since 2001, new months would take many decades to show it. So I plan no follow-up.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
House prices will not be used for another try on countries, in either direction.
