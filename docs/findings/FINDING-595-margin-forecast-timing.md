# FINDING-595 — When could the margin forecast have been made?

**30 December 2026 · Review of [FINDING-510](FINDING-510-why-a-margin-is-high-does-not-help.md)**

Keep the original decision. The split rule failed its stated test. The study
compared different groups of starting years, but it does not establish how a
forecaster with only then-available filings would have performed. No rerun,
new trial, change to a company page or return claim follows.

## What the counts establish

The [plan](../evidence/FINDING-510/plan.md) separates starts. The
[implementation](../evidence/FINDING-510/margin_parts.py) uses the margin
three years later and fits once for all judged years.

| Use | Start years | Outcome years | Known cases | Companies |
| --- | --- | --- | ---: | ---: |
| Fit | 2013–2018 | 2016–2021 | 3,037 | 908 |
| Judge | 2019–2022 | 2022–2025 | 2,299 | 921 |

Each company contributes at most one case per start year. At most 3 × 908
fit outcomes could precede 2019, leaving **at least 313** in 2019–2021.
At most 2 × 921 judged cases could start after 2020, leaving **at least
457** in 2019–2020. The counts alone allow all 313 to end in 2019 and all
457 to start in 2020. They prove neither a particular look-ahead nor its
absence. The code never checks filing availability against forecast time.

There is a separate membership problem. In an invented company with complete
2009–2025 records, adding just one 2025 insurance premium tag removed all ten
starts, including 2019. The yearly filter checks excluded tags over the entire
span. Also, the 1,454 missing outcomes combine both periods. A later year
outside the revenue band or missing a required accounting field suffices.
The aggregate cannot tell us which firms failed or how many judged cases
were lost.

## What the parts measure

Individually clipping components can break the sum specified in the plan.
In the same synthetic check a constant 10% margin had gaps of +24 points
for profit, −8 for equipment and −16 for the remainder. After clipping,
20 − 8 − 16 = **−4** points, while the single gap remains zero. Equal
slopes on the three parts need not recover the single-gap forecast. This
shows a possible difference in the models without estimating its frequency
in the original sample.

For a future independent comparison, freeze the eligible companies and
vintages at each forecast date, fit only on targets already filed, and
give both rules the same treatment of extreme inputs. Count missing
outcomes separately by period. Keep the original one-look sample closed.
