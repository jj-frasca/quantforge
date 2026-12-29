# Finding 534 — Advanced Drainage assumes another $39 million of owner earnings

The [December 28 dossier](../equity/WMS-2026-12-28/README.md) estimates
$516 million of trailing owner earnings. Its [model inputs](../equity/WMS-2026-12-28/inputs.json)
pair a 15.8% starting margin with $3,520 million of sales including more
months of NDS and StormTrap. That implies **$556.160 million**, or
**$40.160 million** more than the narrative. Using the filed amounts
before rounding narrows the gap to **$38.595 million**.

The purchases could generate that cash. The existing bridge does not
show it. The [scenario calculation](../../backend/app/research/equity/scenario.py)
uses the starting margin on the way to the final margin. It does not
deposit the implied starting earnings as a lump sum.

## Match the periods first

All figures below are millions of dollars. Subtract the six months to
September 2025 from the [year to March 2026](https://www.sec.gov/Archives/edgar/data/1604028/000160402826000019/wms-20260331.htm)
and add the [six months to September 2026](https://www.sec.gov/Archives/edgar/data/1604028/000160402826000046/wms-20260930.htm).
Use the statements of operations and cash flows and the acquisition
notes in both filings. Extra decimals allow reconciliation.

| Item | March year | Remove first half | Add latest half | Trailing year |
| --- | ---: | ---: | ---: | ---: |
| Reported sales | 3,050.376 | 1,680.261 | 1,890.518 | 3,260.633 |
| Sales including NDS for the whole period | 3,289.692 | 1,839.467 | 1,890.518 | 3,340.743 |
| Operating cash | 819.054 | 509.843 | 458.247 | 767.458 |
| Capital spending | 249.766 | 111.018 | 98.758 | 237.506 |
| Finance lease payments | 40.602 | 17.171 | 19.052 | 42.483 |
| Share compensation | 32.354 | 16.981 | 24.531 | 39.904 |

Deduct the last three rows from operating cash and add the dossier's
estimated $70 million of after-tax interest. That gives **$517.565
million**, or **15.873%** of reported sales. Holding that cash fixed
against $3,520 million gives **14.704%**. This is a denominator check,
not an estimate that the extra businesses earn nothing. The calculation
retains the dossier's lease convention and consolidated operating cash,
including outflows of $0.307 million and $5.486 million from discontinued
operations in the March year and latest half respectively.

## What the acquired businesses would need to contribute

NDS closed February 2. The unaudited combined figures add $80.110
million for the missing October–January period. Adding the [StormTrap
announcement's](https://www.sec.gov/Archives/edgar/data/1604028/000119312526413092/d119803dex991.htm)
approximate $165 million gives $3,505.743 million, $14.257 million
below the model. StormTrap's year ended in July, so this comparison
cannot establish an exact September total.

The implied $38.595 million on the model's additional $259.367 million
of sales requires **14.880%** conversion. StormTrap alone reported
roughly $40 million of adjusted EBITDA. Counting all of it would more than
cover the gap but would ignore taxes, reinvestment, working capital
and compensation. NDS could contribute as well. The operating cash for
the missing periods remains unresolved.

At the February review, reconcile continuing cash generation for the
same acquired months and identify any adjustments for integration,
lease payments and share pay. Compare the combined increment with
$38.595 million before treating 15.8% as supported. No revised valuation,
strategy trial, holdout, trading cost or alpha claim follows from this
single-company check. The original assumptions remain unchanged.
