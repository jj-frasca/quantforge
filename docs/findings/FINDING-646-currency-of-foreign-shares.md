# FINDING-646 — Foreign-currency risk proxy missed the early-period hurdle

- **Date** 2026-12-31
- **Session** Claude #467
- **Protocol** [ADR-601](../adr/ADR-601-currency-of-foreign-shares.md), frozen in `d6f522d13` before any result was computed
- **Results** [early.json](../evidence/ADR-601/early.json), run once on January 1977 to December 2005, and the [mark of that attempt](../evidence/ADR-601/early-attempt.json)

**The 1977–2005 development sample failed the prespecified hurdle for this mix.** Someone held 70 % US and 30 % foreign shares. Taking the currency out lowered the yearly risk by 0.13 points. The rule needed 0.65.
**None of the 109 windows of 20 years met it,** and 37 were needed. The idea is retired, and the years after 2005 stay closed.

| January 1977 to December 2005 | US shares only | With foreign shares and their currency | With foreign shares, currency taken out |
|---|---|---|---|
| Yearly risk | 15.42 % | 14.12 % | 13.99 % |
| Worst fall | −45.0 % | −43.9 % | −43.6 % |

| What the rule asked | Result | Needed |
|---|---|---|
| Risk lower over all 29 years | 0.13 points | 0.65 |
| In the first half, in the second half | 0.12 and 0.15 points | 0.30 in each |
| 95 % interval of the difference | −0.18 to +0.45 points | above zero |
| Smaller worst fall | yes, by 0.3 points | yes |

## What it means

- **The interval reaches only 0.45 points.** Under the illustrative hedge-cost and risk-value assumptions in ADR-601, even that upper endpoint falls below the required 0.65 points. This is not a measured hedge-cost or investable-return comparison.
- **Adding foreign shares itself did more.** It lowered the risk by 1.3 points with the currency left in. That was not the question, and it says nothing about returns.

## What it does not mean

- **It does not say which fund to buy.** The figure without the currency is a proxy. A real hedge also earns or pays the difference between two interest rates, and the data have none.
- **It does not cover the years after 2005.** Currencies may have moved with shares differently since. The plan was to look there only after a good early result.
- **It is one mix.** With a larger foreign part, or with single countries, the answer could differ. ADR-601 rules out trying those on these returns.
- The 0.65 points rest on two assumptions of mine, about the cost of a hedge and the worth of a point of risk. With no cost at all, the interval would still include zero.

## Checks

- The program and its 63 tests were reviewed independently on invented numbers before the run.
- The result has not been recalculated with separate code. The plan allowed one evaluation.

Nothing changes in any book, page, order or gate. The count of ideas about returns stays as it was, because this was a question about risk.
