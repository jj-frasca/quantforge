# FINDING-563: countries with cheap currencies pass the test, but the gain has faded

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-566](../adr/ADR-566-cheap-currencies.md), frozen in `aeb0d65fa` before the result of the idea was computed here
- **Results** [result.json](../evidence/FINDING-563/result.json), run once from June 1977 to December 2025. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: supported by the rule fixed in advance, and not a lead.** On top of US shares, holding the countries whose real exchange rate had fallen most and owing those where it had risen most added 1.2 points a year. Since late 2001 it added 0.1.

| | Result | Needed |
|---|---|---|
| Gain a year, after costs | +1.2 points | above zero |
| p-value for more return | 0.001 | |
| p-value for more return for the risk | 0.009 | |
| Larger p-value | **0.009** | 0.05 |
| First half | +2.3 points | above zero |
| Second half, from September 2001 | **+0.1 points** | above zero |
| Since January 2021 | +0.2 points | |
| Return for the risk (US shares alone: 0.56) | 0.61 | above 0.56 |

**What to make of it**

- **The effect looks real in the older years.** Multiplied by four for the four country ideas frozen that day, the p-value is 0.04. The papers behind the idea report the same with other data.
- **It has mostly gone.** The last 24 years, which are the ones that matter to an investor today, gave next to nothing. The euro may be part of the reason, because its members no longer have currencies of their own that can become cheap. I did not test that.
- **It is not new.** Most of the good years were already in the papers behind the idea.
- **It does not pass a bar that counts every idea.** With 212 ideas in the ledger, a p-value near 0.0002 would be needed.
- Futures did not exist for many of these countries in the good years.

**What would change my mind**

A gain after 2025, or in countries this test did not use, large enough to beat the S&P 500 after a bar that counts every idea. At the pace since 2001 that would take many decades. So I plan no follow-up.

I recomputed the gain, both halves and the return for risk with separate code and got the same.
These rates will not be used for another try on countries or currencies, in either direction.
