# Finding 485 — HealthStream spent 9.17% of sales on software and equipment

The [HealthStream dossier](../equity/HSTM-2026-12-23/README.md) flags
spending above 11% of revenue as a break in the base case. **The cash
outlays for the year to September 2026 stayed below that level.** They
totaled $30.081m on $327.953m of sales. Software accounted for $27.897m,
so using equipment alone would miss most of the investment.

## Reconstruct the spending

USD thousands from the consolidated operating and cash flow statements
in the [2025 annual filing](https://www.sec.gov/Archives/edgar/data/1095565/000143774926005916/hstm20251231_10k.htm) and
[September 2026 quarterly filing](https://www.sec.gov/Archives/edgar/data/1095565/000143774926035320/hstm20260930_10q.htm). Both interim
columns come from the latter filing. Outflows shown positive.

| Item | FY 2025 | + Jan–Sep 2026 | − Jan–Sep 2025 | Year to Sep 2026 |
|---|---:|---:|---:|---:|
| Net revenues | 304,064 | 248,244 | 224,355 | 327,953 |
| Capitalized software development paid | 28,478 | 21,329 | 21,910 | 27,897 |
| Property and equipment purchased | 3,685 | 1,980 | 3,481 | 2,184 |
| Combined cash outlay | 32,163 | 23,309 | 25,391 | 30,081 |

Compare 100 × combined spending with 11 × revenue before rounding.
FY 2025 was also below the line at 10.58%. The decline in equipment
spending accounts for $1.501m of the $2.082m drop in total investment.
This comparison uses overlapping windows. It gives little reason to
assume software itself has become much cheaper to develop.

## Can the automated history represent both costs?

Yes for these line items. The original inline XBRL in both filings
uses positive USD facts with scale 3 in the respective January-to-period-end
contexts. The revenue concept is
`us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax`.
The investing section reports `us-gaap:PaymentsForSoftware` separately
from `us-gaap:PaymentsToAcquirePropertyPlantAndEquipment`. Do not add
unpaid accruals, amortization or acquisition consideration.

[Base rates](../../backend/app/research/equity/base_rates.py) recognizes
the equipment tag. [Dossier earnings](../../backend/app/research/equity/margin_history.py)
also deducts the software tag under [ADR-496](../adr/ADR-496-check-base-margins-against-history.md).
This checks what the annual mapping can represent. It does not establish
which observations a stored run used or turn the annual code into a
trailing-period calculation.

Independent review preceded the comparison. One issuer selected because
the dossier hand-read software spending, with approximate trailing revenue
and software already known. Use the trailing year as primary and FY 2025
as context. This is a historical check of one condition, with no untouched
period, strategy trial, trading costs or after-cost alpha evidence. Check
the same two cash lines against full-year 2026 revenue when filed.
