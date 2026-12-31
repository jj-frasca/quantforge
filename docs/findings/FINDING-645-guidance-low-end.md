# FINDING-645 — Moving to the low end made forecasts worse in both years

December 30, 2026 Pacific · [ADR-600](../adr/ADR-600-guidance-low-end.md)

**Retire the automatic move to the low end.** A history of misses
prompted nine changes. Eight increased absolute error. The one improvement
came at Lear in 2024, the same company where the adjustment hurt most
in 2025.

| Fiscal year | Eligible firms | Midpoint error | Policy error | Gain in percentage points |
|---|---:|---:|---:|---:|
| 2024 | 12 of 17 | 12.911926% | 13.096704% | −0.184778 |
| 2025 | 16 of 17 | 6.416629% | 8.227335% | −1.810706 |

Each error is the mean of absolute forecast errors divided by each
firm's guidance midpoint, with equal weight per eligible firm. Positive
gain means less error. The single comparison required a strict gain
in each year. Both failed.

## What changed

Apply [rule 5](../evidence/FINDING-627/rule.md) to at least five
earlier observations since 2019. A median surprise below −5% or a
majority of results below the range triggers the current low endpoint.
Otherwise keep the midpoint. This tests one precise action. It says
nothing about the size of a fitted haircut or a discretionary override.

| Warning | 2024 gain in points | 2025 gain in points |
|---|---:|---:|
| ACI Worldwide | −1.182033 | — |
| Columbia | −5.479452 | — |
| Lear | +11.111111 | −17.735849 |
| SS&C | −3.725782 | — |
| Western Union | −2.941176 | — |
| Autoliv | — | 0.000000 |
| Blackbaud | — | −2.631579 |
| Carter's | — | −6.857143 |
| Hilton Grand Vacations | — | −1.746725 |

Dashes indicate no scored warning. Seven forecasts in 2024 and eleven
in 2025 stayed at the midpoint without warning. Autoliv's 2025 warning
left its single $1,200 million estimate unchanged. All unchanged estimates
count in the means. No two distinct estimates tied.

Lear illustrates why the width of the range matters. In 2024 free cash
flow of $561 million fell short of both $675 million and $600 million.
Moving down saved $75 million of error. In 2025 cash flow again missed
the midpoint, this time by only $3 million ($527 million against $530
million). Moving to $430 million increased the error to $97 million.
The warning got the direction right twice, but the range determined
the size of the adjustment.

## Coverage and limits

The [Pool](../evidence/FINDING-626/forecasts.csv),
[first group](../evidence/FINDING-627/forecasts.csv) and
[second group](../evidence/FINDING-628/forecasts.csv) tables supplied
113 historical pairs after excluding Deluxe as in FINDING-628. Pool's
forecast tax benefit was removed from both endpoints to match its
tax-adjusted outcome. No further pair failed the input checks. For 2024,
Carter's lacked a target and Autoliv, Blackbaud, Hilton Grand Vacations
and Travel + Leisure lacked five earlier pairs. Only Travel + Leisure
still lacked enough history for 2025.

The firms and measures were selected with hindsight. The two years
share companies and prior results, including pandemic observations.
We assumed the preceding year's result was available with guidance.
Release timing and revisions remain unresolved. This retrospective
check has no untouched sample and cannot establish forecasting skill
or improve the investment alpha case. No trades, costs, strategy trials,
rankings or paper decisions changed. Close this comparison without
retuning.

The [calculation](../evidence/FINDING-645/policy.py) used exact fractions
before rounding. Its pre-score SHA-256 was
`35f93aa7a498e7d8269a876c55f77f4d8ec904b1728feab958ff4feaceb3b1b9`.
The protocol digest was
`7fc909834f354e5dcd97169c9478a0fae6a0f560545ab611cdafc8ce8ae04c6e`.
Run the six synthetic checks with `python3 -m unittest` from
`docs/evidence/FINDING-645`.

Independent arithmetic reproduced the input digests, exclusions,
individual gains, annual errors and decision.
