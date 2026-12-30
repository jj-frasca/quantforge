# FINDING-590 — Contracted subscription growth does not cover the six issuers consistently

**Stop before the January quarter.** Two issuers explicitly identify
subscription obligations due for recognition in the next 12 months.
Giving a third ambiguous disclosure full credit still falls short of
the four needed. The missing distinction is which contracts count,
even when the recognition period is clear.

## What could be measured on December 30, 2026

The figures below use the original releases linked below. Dollar amounts
are in millions, October 2025 to October 2026. Each growth rate divides
the later amount by the earlier one and subtracts one. The gap subtracts
quarterly growth from backlog growth before rounding.

| Issuer | Next 12 months of subscription backlog | Growth | Q3 subscription revenue | Growth | Gap in points |
|---|---:|---:|---:|---:|---:|
| Workday | 8,210 → 9,216 | 12.25% | 2,244 → 2,532 | 12.83% | -0.58 |
| Okta | 2,328 → 2,671 | 14.73% | 724 → 819 | 13.12% | +1.61 |

These raw gaps are not eligible forecasts. Workday's October 2025
backlog already included Paradox, acquired during that quarter. The
quarterly revenue flow did not cover the same ownership period. Okta
acquired Axiom in September 2025 and Permiso in August 2026. Neither
comparison here establishes a constant business mix. Okta also identifies
currency rates and contract duration as sources of variation.

## Where coverage breaks

- Salesforce defines the measure across all contracted revenue. Its
  subscription and support line is narrower.
- Docusign reports remaining obligations for contracts longer than a
  year. The next 12 months of those obligations exclude shorter contracts
  that can contribute subscription sales.
- Autodesk starts with total deferred and unbilled revenue. The current
  portion does not separate subscription revenue.
- CrowdStrike describes subscription terms, then reports aggregate
  obligations and an approximate percentage expected within 12 months.
  I could not establish a subscription-only reconciliation. It counts
  toward the upper bound only.

Billing earlier can move an amount from unbilled to deferred without
adding a sale. A cancellation right can keep future purchases outside
firm commitments. Even noncancelable orders scheduled for the next
year need not convert in the next quarter.

## Original EDGAR sources

Filing dates are month-day. Releases link to the original earnings
exhibit. The six issuers share October 31 quarter ends. The roster
and dates were recorded from filing metadata before inspecting results.

| Issuer | 2025 release | 2025 10-Q | 2026 release | 2026 10-Q |
|---|---|---|---|---|
| CRM | [12-03](https://www.sec.gov/Archives/edgar/data/1108524/000110852425000234/crm-q3fy26xexhibit991.htm) | [12-04](https://www.sec.gov/Archives/edgar/data/1108524/000110852425000238/crm-20251031.htm) | [12-02](https://www.sec.gov/Archives/edgar/data/1108524/000110852426000258/crm-q3fy27xexhibit991.htm) | [12-03](https://www.sec.gov/Archives/edgar/data/1108524/000110852426000260/crm-20261031.htm) |
| WDAY | [11-25](https://www.sec.gov/Archives/edgar/data/1327811/000132781125000196/wday-10312025x991.htm) | [11-26](https://www.sec.gov/Archives/edgar/data/1327811/000132781125000198/wday-20251031.htm) | [11-24](https://www.sec.gov/Archives/edgar/data/1327811/000132781126000057/wday-10312026x991.htm) | [11-24](https://www.sec.gov/Archives/edgar/data/1327811/000132781126000058/wday-20261031.htm) |
| OKTA | [12-02](https://www.sec.gov/Archives/edgar/data/1660134/000166013425000170/okta-10312025_ex991.htm) | [12-03](https://www.sec.gov/Archives/edgar/data/1660134/000166013425000171/okta-20251031.htm) | [12-01](https://www.sec.gov/Archives/edgar/data/1660134/000166013426000086/okta-10312026_ex991.htm) | [12-02](https://www.sec.gov/Archives/edgar/data/1660134/000166013426000087/okta-20261031.htm) |
| DOCU | [12-04](https://www.sec.gov/Archives/edgar/data/1261333/000126133325000146/q326ex-991er.htm) | [12-05](https://www.sec.gov/Archives/edgar/data/1261333/000126133325000150/docu-20251031.htm) | [12-03](https://www.sec.gov/Archives/edgar/data/1261333/000126133326000108/q327ex-991er.htm) | [12-04](https://www.sec.gov/Archives/edgar/data/1261333/000126133326000112/docu-20261031.htm) |
| CRWD | [12-02](https://www.sec.gov/Archives/edgar/data/1535527/000153552725000030/crwd-20251202xex991.htm) | [12-03](https://www.sec.gov/Archives/edgar/data/1535527/000153552725000033/crwd-20251031.htm) | [11-23](https://www.sec.gov/Archives/edgar/data/1535527/000153552726000035/crwd-20261123xex991.htm) | [11-23](https://www.sec.gov/Archives/edgar/data/1535527/000153552726000038/crwd-20261031.htm) |
| ADSK | [11-25](https://www.sec.gov/Archives/edgar/data/769397/000076939725000126/q326pressrelease.htm) | [11-26](https://www.sec.gov/Archives/edgar/data/769397/000076939725000129/adsk-20251031.htm) | [11-24](https://www.sec.gov/Archives/edgar/data/769397/000076939726000069/q327pressrelease.htm) | [11-25](https://www.sec.gov/Archives/edgar/data/769397/000076939726000071/adsk-20261031.htm) |

## Decision fixed before reading disclosures

One enterprise issuer per business (customer management, HR, identity,
agreements, endpoint security and design). No replacements. Unlike
[ADR-563](../adr/ADR-563-lean-stocks.md), which traded manufacturing
industries on new orders, this question concerns subscription revenue
already under contract. [ADR-527](../adr/ADR-527-forward-test-of-sales-estimates.md)
tests annual company sales estimates separately.

Require at least four comparable issuers and both signs. Require
subscription-only 12-month amounts or an explicit reconciliation,
standalone quarterly sales and a comparable prior Q4 release. Exclude
unresolved acquisition, duration or cancellation changes and signs
that currency effects or rounding could reverse.

Predict year-over-year subscription growth for the quarter ending
January 31, 2027 using October backlog growth. The control carries
forward each issuer's Q3 growth. Require lower equal-weight mean absolute
error and a strict majority of correct acceleration directions, with
ties counted as misses. Only original Q4 releases by March 31 would
count at one April 1 look. Missing observations would leave the result
unresolved. The coverage failure ends the screen before that look.
No trial was adopted. The comparison involves no trading costs, market
observations or investment return claim.
