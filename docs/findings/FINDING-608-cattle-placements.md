# FINDING-608 — Recent marketings beat cattle placements

**Retire the five-month forecast.** Across 55 months, using gross placements
increased average absolute error by 2.04 percentage points compared with
carrying forward the latest year-over-year growth in marketings.

| Forecast of US fed cattle marketings growth | Sum of absolute errors (pp) | Mean absolute error (pp) |
| --- | ---: | ---: |
| Gross placement growth | 362 | 6.582 |
| Latest marketing growth | 250 | 4.545 |

Placements won 20 comparisons, tied one and lost 34. They needed a lower
mean error and more wins than losses under [ADR-595](../adr/ADR-595-cattle-placements.md).
They met neither condition. Keep placements out of processor supply assumptions
as a stand-alone five-month forecast. Time on feed varies, so cattle placed
in one month need not reach market together. The comparison cannot establish
why the rule failed.

## What was known when

Each forecast used the national 1,000-head-or-more capacity table available
by the end of the release day, Eastern time. For example, the 24 January 2014
issue reported December 2013 placements at 101% of a year earlier and
marketings at 99%. The forecasts of May 2014 growth were therefore +1% and
−1%. The June issue supplied the first May outcome. The last origin was
July 2018 for November 2018. Every origin preceded its target month.

The [60 dated reports and printed indexes](../evidence/FINDING-608/issues.md)
come from USDA NASS via the National Agricultural Library, Agricultural
Research Service, USDA. Reviewed 30 December 2026. Two extra archive entries
did not create observations. The [23 June 2018 copy](https://esmis.nal.usda.gov/sites/default/release-files/m326m174z/qr46r2141/n009w3638/CattOnFe-06-23-2018.txt)
is byte-identical to the 22 June release and carries the same internal date.
[10 December 2018](https://esmis.nal.usda.gov/publication/cattle-feed/2018-12-10)
is a scheduling notice. The archive establishes issue identity, without
independently proving that bytes never changed after publication.

The protocol was frozen before retrieval at SHA-256
`443facd02bdc9b2f0cf4d1e2acc16a31edc72f69fd83846235cd2a9969922ddc`.
Independent extraction of the United States rows in the by-state tables
matched all 55 placement and 60 marketing indexes. Independent arithmetic
confirmed all 55 pairs, both totals and the decision. Reproduce the arithmetic
offline with `python3 docs/evidence/FINDING-608/marketings.py`. Each receipt
row through July 2018 pairs with the row five positions below it.

One historical development comparison. The director had seen some marketings
in search excerpts. Annual comparisons overlap. No untouched validation,
alternative lag, later period or strategy trial. Shipments for slaughter do
not measure a particular company's throughput or margin. No positions,
transaction costs or index returns were evaluated. The alpha case is unchanged.
