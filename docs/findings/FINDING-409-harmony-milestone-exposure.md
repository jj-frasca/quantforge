# FINDING-409 — Harmony's contingent purchase price

**The $550m figure covers the fixed-dollar milestones. A separate payment
depends on sales and royalties after generic entry.** The December 23
[Harmony dossier](../equity/HRMY-2026-12-23/README.md) leaves that exposure
unstated. Its base allowance of $75m also needs a product-level explanation.
Removing that allowance entirely would still leave modeled proceeds at
$40.97 per share versus $51.91 needed to match the assumed index return.

## What the December agreement says

The [joint announcement](https://www.sec.gov/Archives/edgar/data/1802665/000110465926137591/hrmy-ex99d1.htm)
quotes $585m upfront subject to adjustments, plus up to $550m, and separately
mentions possible royalty-like payments. The [merger agreement, §3.10](https://www.sec.gov/Archives/edgar/data/1802665/000110465926137591/hrmy-ex2d1.htm)
sets out these one-time amounts in USD millions, conditional on closing.

| Component | Trigger | Payment |
|---|---|---:|
| Regulatory | First qualifying approval of either NRL product, once across both | 50 |
| Annual | Defined milestone product net sales plus royalty receipts above 625 and 750 | 75 and 100 |
| Annual | An NRL product's net sales above 250 and 500 | 50 and 100 |
| Cumulative | Defined milestone product net sales plus royalty receipts above 3,700 through generic entry | 175 |

All four annual payments together are capped at $325m. The fixed amounts
thus total at most $50m + $325m + $175m. The cumulative clock begins at
the earlier of the first day of the closing month and February 1, 2027.

Section 3.10(d) adds a different obligation. The [8-K, Item 1.01](https://www.sec.gov/Archives/edgar/data/1802665/000110465926137591/hrmy-20261215x8k.htm)
describes a percentage on qualifying sales and royalties above $250m over
the two years beginning with generic entry. The public agreement redacts
the formula. The relevant generic competes with a **Neurelis milestone
product**, not Wakix. A Wakix ruling cannot date this obligation. No dollar
estimate follows without the missing rate.

## Does the modeled payment follow from the scenarios?

A parallel review also identified the separate payment and
checked the zero-claim case. The additional question here is whether the
bear case’s explicit product growth clears the prorated or full trigger.
Both checks were fixed before calculation against the known
[inputs at 34bab12da](../equity/HRMY-2026-12-23/inputs.json).

1. **Bear case, product sales.** Only this case specifies 8% annual Valtoco
   growth. Annualize the announcement's unaudited $272m through Q3 2026
   as 272 × 4/3 and compound at 8%. The resulting 2027–29 figures are
   $391.68m, $423.01m and $456.86m. None exceeds $625m. For a closing
   on or after February 1, the agreement's 2027 example counts February
   through December, including eligible pre-close sales. At uniform sales
   that gives $359.04m versus a threshold around $572.92m and a prorated
   $68.75m payment if triggered. This assumes comparable sales definitions
   and no additional receipts. Other products, royalties, seasonality or
   later years could change the answer. Valtoco alone on this path does
   not explain the bear case's $75m.
2. **Base case, materiality.** Its 5% growth applies to combined revenue.
   That cannot identify the qualifying sales trajectory. Keep the 59.7m
   shares, earnings, exit multiple and every other assumption fixed. The
   model subtracts the claim once, so deleting it adds $75m / 59.7m shares
   = $1.2563 to the published $39.7103. ADR-489 forward evaluation at zero
   claims agrees within 1e−12 dollars per share. Even before trading costs the
   result falls short of $41.21 × 1.08³. This bounds the effect of removing
   one assumed payment only.

At the next review, separate amounts triggered before the forecast ends
from contingent costs embedded in the value of the remaining business.
Request a bridge from product sales to contractual receipts, starting
with the actual closing date. Leave unquantified obligations visible and
avoid charging the same obligation twice. No published case changes here.
This selected-company review adds no market observations, strategy trials,
probabilities or evidence of outperformance.
