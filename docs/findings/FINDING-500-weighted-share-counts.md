# Finding 500 — Adding share averages can overstate earnings per share

The dossier guide already warned readers to disregard trailing sums of
average shares. The facts command still supplied a number. With changing
share counts, the arithmetic can make growth from buybacks look too large.

## Reproduction

Assume 100 basic shares throughout a 52-week year. At the start of the
next year the count falls to 80 and stays there for 26 weeks. The latest
52 weeks contain 26 weeks at each level, averaging 90. The command used
the prior year plus this half less the prior half and returned 80.
For the same $720 of basic earnings, that gives $9 per share instead of $8.
This example assumes no other adjustments. It gives no general direction
of error for companies issuing shares.

## Scope

At a45fa96a4, inspect only the figures in the 411 saved dossier facts files.
For each of the following concepts count non-null trailing values where the
recorded period end is later than the last annual key.

| Concept | Later non-null | Null |
| --- | ---: | ---: |
| WeightedAverageNumberOfSharesOutstandingBasic | 0 | 0 |
| WeightedAverageNumberOfDilutedSharesOutstanding | 11 | 1 |
| WeightedAverageNumberOfSharesOutstandingBasicAndDiluted | 0 | 0 |

The eleven candidates occur in eleven files. The saved values alone do
not establish how each was built or whether it differs from a correct
average. No published inputs, returns or historical receipts were changed.

## Decision

Apply the [ADR-493 refusal](../adr/ADR-493-refuse-unsupported-trailing-years.md)
to interim arithmetic for these three concepts. Preserve annual observations
and return a directly filed annual average at its own year end. Keep additive
share flows such as repurchases available. For other concepts the caller
still needs to establish additivity. Do not estimate a diluted denominator
from rounded period averages. Use the latest filing for valuation shares.

Independent review preceded the inventory and synthetic comparison. The
command and both calculation interfaces now refuse the invalid sum.
No strategy trials, holdout observations, market data or trading costs.
This corrects a reporting risk and supplies no new evidence of alpha.
