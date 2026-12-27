# FINDING-442 — What accounts for H&R Block’s $92m investment gap?

2026-12-26 Pacific · Historical accounting review of [FINDING-420](FINDING-420-do-the-survivors-earn-on-new-money.md)

**The balance outside property, intangibles and goodwill accounts for
$41.8m of the $91.8m difference.** This falls short of the prespecified
half-gap test. About $50m remains between the change in those three asset
classes after restoring prior charges and the published spending estimate.
The reported 26.6% incremental return still lacks a complete cash bridge.

## Balance sheet reconstruction

Use the consolidated balance sheets in the [April 2019 10-K](https://www.sec.gov/Archives/edgar/data/12659/000157484219000022/hrb2019043010k.htm)
and [June 2026 10-K](https://www.sec.gov/Archives/edgar/data/12659/000001265926000026/hrb-20260630.htm).
Amounts in $m, with liabilities negative. Retain restricted cash because
both reports describe it mainly as money held for captive insurance claims.
Remove only unrestricted cash and funded debt from the asset-side bridge.

| Balance | April 2019 | June 2026 | Change |
|---|---:|---:|---:|
| Property and equipment, net | 212.092 | 141.456 | −70.636 |
| Intangibles, net | 342.493 | 266.986 | −75.507 |
| Goodwill | 519.937 | 812.543 | +292.606 |
| **Three asset classes** | **1,074.522** | **1,220.985** | **+146.463** |
| Restricted cash | 135.577 | 19.195 | −116.382 |
| Receivables | 138.965 | 58.248 | −80.717 |
| Prepaid and other current assets | 146.667 | 89.408 | −57.259 |
| Other noncurrent assets | 90.085 | 72.423 | −17.662 |
| Payables and accrued expenses | −249.525 | −156.330 | +93.195 |
| Accrued pay and payroll taxes | −196.527 | −121.878 | +74.649 |
| Deferred revenue and other liabilities, both maturities | −349.858 | −328.458 | +21.400 |
| Tax assets and taxes receivable less tax liabilities and reserves | −327.900 | −190.099 | +137.801 |
| Operating lease asset less both lease liabilities | Unrecognized | −13.219 | −13.219 |
| **All other net balances** | **−612.516** | **−570.710** | **+41.806** |
| **Capital** | **462.006** | **650.275** | **+188.269** |

Both balance sheets tie to the dollar precision reported ($000). Independently,
equity plus debt less unrestricted cash gives 541.527 + 1,492.629 − 1,572.150
and 117.488 + 1,491.493 − 958.706 respectively. The tax row combines
141.979 − 271.973 − 197.906 and 239.745 − 266.184 − 163.660.
Operating leases entered the balance sheet on [May 1, 2019](https://www.sec.gov/Archives/edgar/data/12659/000157484220000021/hrb2020043010k.htm).
Deferred rent and incentives were reclassified. The earlier absence of a
separate line says nothing about the size of the rental commitment. The
later net is 597.641 − 228.760 − 382.100. Omitting it would change the
answer to the half-gap test.

## Bridge to the corrected estimate

Use [the original annual rows](../evidence/FINDING-420/capital-years.json)
with [the correction](../evidence/FINDING-420/corrections.json). Restore
amortization of 83.6, **83.4**, **13.8**, 77.5, 72.0, 61.1, 47.7 and 47.4,
including corrected FY2021 and the May–June transition. Add the $106m
write-down once. The total restored is $592.5m. Thus $188.269m + $592.5m
rounds to the corrected $780.8m. Keep the parent's rounded spending proxy
of $500m capex + $687m acquisitions − $498m depreciation = $689m.

- Other net balances contribute **+$41.806m**.
- The three asset classes contribute **+$49.963m** beyond the proxy
  (146.463 + 592.5 − 689).
- Together these give **+$91.769m** using rounded flows. Even $1.5m of
  combined rounding in the proxy would leave the first contribution below half.

## Limits and decision

One issuer selected for a known unresolved difference. Independent review
preceded the calculation. The session log fixed both dates, agreement
within $0.1m of the parent and a signed contribution exceeding +$45.9m.
No strategy trials, untouched return window, trading costs or new valuation.
The April and June endpoints differ seasonally. Tax and restricted balances
move sharply in opposite directions. Acquisitions can include working capital
and deferred tax, and exchange rates can move carrying values. This identity
does not trace cash paid or establish a recurring reinvestment rate.

Next reconcile acquisitions at fair value to cash paid, including deferred
consideration, translation and disposals, before treating the $50m as
explained. No improvement to the alpha case.
