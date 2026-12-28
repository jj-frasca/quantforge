# Finding 503 — A trailing sum can turn average borrowing negative

The dossier command used the last year plus the current interim period
less its prior comparison for measures that depend on a denominator.
That rule can overstate tax and understate debt at the same time.

## Reproduction

In the QF-247 synthetic example, each block lasts 26 weeks. The annual
filing combines A and B. The interim filing gives C and comparative A.

| Measure | A | B | C | Filed A+B | Old trailing sum | B+C from components |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Average credit line drawn | 100 | 40 | 20 | 70 | −10 | 30 |
| Pretax income | 200 | 600 | 200 | 800 | 800 | 800 |
| Tax expense | 20 | 180 | 40 | 200 | 220 | 220 |
| Effective tax rate | 10% | 30% | 20% | 25% | 35% | 27.5% |
| Basic shares, constant within each block | 200 | 100 | 100 | 150 | — | 100 |
| Basic EPS | 0.90 | 4.20 | 1.60 | 4.00 | 4.70 | 5.80 |

The trailing rate uses 220 divided by 800. Basic EPS takes 580 of net
income divided by 100 shares. Annual and interim ratios alone do not
supply those denominators. The command leaves the unsupported value
null with a reason under [ADR-493](../adr/ADR-493-refuse-unsupported-trailing-years.md).

## Scope and verification

The [shared reader](../../backend/app/research/equity/facts.py) identifies
basic and diluted EPS for total and continuing earnings, the continuing
effective tax rate, and average balances on credit lines and short-term
debt. QF-253 binds these seven concepts to the [2026 US GAAP taxonomy](https://xbrl.fasb.org/us-gaap/2026/us-gaap-2026.zip).
The decision uses exact concepts. Units alone cannot distinguish average
debt from a cash flow. Other tags still require evidence of additivity.

The original handoff stopped at a base mismatch. Independent review on
60abea2ec verified the same 22 source files, isolated forward and reverse
index checks on both bases and the same two changed code paths. Both the
13-week and 26-week interim exercises preserved annual output and matched
tax amounts. The [regressions](../../backend/tests/unit/test_equity_period_measures.py)
failed for all seven measures before the change. All 70 focused cases then
passed. The earlier [weighted share rule](FINDING-500-weighted-share-counts.md)
remains in effect.

No historical dossiers were regenerated or scored. The frequency and
valuation effect in actual filings remain unknown. No market observations,
holdout, trading costs or strategy trials entered this accounting check.
