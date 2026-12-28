# FINDING-470 — KinderCare added about $143m of capital after 2022

The [Bright Horizons comparison](FINDING-420-do-the-survivors-earn-on-new-money.md)
shows KinderCare earning −11% on $1,502.6m added. Its opening debt
was recorded as zero. Restoring **$1,359.348m already owed** reduces
the denominator to about $143.3m. The negative sign survives. The
estimated ratio falls to **about −115%**.

This ratio compares a decline in annual operating earnings with a
relatively small increase in capital. It is neither a shareholder loss
nor a measure of what the new projects alone earned.

## Reconcile the borrowing balances

The [IPO prospectus](https://www.sec.gov/Archives/edgar/data/1873529/000119312524235226/d760946d424b4.htm)
contains historical consolidated balance sheets for KinderCare
Learning Companies, Inc. December 2022 equity of $407.686m and cash
of $105.206m match the [rounded input row](../evidence/FINDING-420/capital-years.json).
The [FY2025 annual report](https://www.sec.gov/Archives/edgar/data/1873529/000119312526106342/klc-20260103.htm)
continues the same consolidated issuer. Note 1 describes the 2024
share conversion and offering. Do not apply IPO repayments to 2022.

| USD millions | Dec 31, 2022 | Dec 30, 2023 | Jan 3, 2026 |
|---|---:|---:|---:|
| First lien loans | 1,124.263 | 1,321.687 | 957.153 |
| Second lien loans | 189.561 | 0 | 0 |
| Senior secured notes | 56.328 | 0 | 0 |
| Less net issuance costs | (10.804) | (71.463) | (29.608) |
| **Debt at carrying value** | **1,359.348** | **1,250.224** | **927.545** |
| Current portion | 11.772 | 13.250 | 9.620 |
| Noncurrent debt, net | 1,291.846 | 1,236.974 | 917.925 |
| Separately presented related-party debt, net | 55.730 | 0 | 0 |

The last three rows independently sum to the bold line in each
column. In 2022 the debt note already includes the notes issued to
members of KC Parent. Adding the related-party line again to that
total would double count it. Those notes were repaid in June 2023.
The 2023 overlap and final debt round to the published $1,250.2m
and $927.5m. Neither operating leases nor finance leases in other
liabilities enter this borrowing definition.

## Apply the original test

Using the [existing calculation](../../backend/app/research/equity/capital_returns.py)
and the rounded published inputs in millions:

- Opening capital rises from 302.5 to 1,661.848.
- Capital added falls from 1,502.6 to 143.252. This exceeds 5% of
  corrected opening capital, about 83.1, so the ratio remains eligible.
- The unchanged annual profit change of −220.5 times 75%, divided
  by 143.252, gives −115.44% before allowing for input rounding.

Independent review fixed the start, end, overlap and eligibility rule
before inspection. Only the flagged debt input changed. The non-debt
inputs, including impairments and the different fiscal year lengths,
remain as published. This historical reconciliation leaves the
original ranking intact. It adds no strategy trial, untouched sample,
trading cost measurement or evidence of after-cost alpha.
