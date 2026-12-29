# FINDING-413 — Does Deluxe's cash guidance support the valuation?

**Management's 2027 cash target could fund the first year of the
[Deluxe base case](../equity/DLX-2026-12-23/README.md).** At the midpoint,
deducting trailing stock pay leaves $178m against $163.28m needed after
interest. That $14.72m cushion is conditional. The target covers one year,
and I could not verify trailing finance lease principal separately.
The original lease-adjusted test remains unresolved. Keep the wait decision.

## Bridge to cash after interest

The [December investor presentation, slides 73 and 86](https://www.sec.gov/Archives/edgar/data/27996/000002799626000141/exhibit992120220268-k.htm)
guides to $200m–$210m of free cash flow and $2.12bn–$2.16bn of revenue
in 2027. Its growth comparison includes a full year of Celero and removes
Safeguard and Promo from the baseline. The
[September 10-Q](https://www.sec.gov/Archives/edgar/data/27996/000002799626000135/dlx-20260930.htm)
illustrates the definition. Operating cash of $215.9m less $81.0m of
capital purchases leaves $134.9m in nine months. Interest paid already
affects operating cash. Do not deduct interest or capex again.

- **Stock pay.** Use the [2025 10-K](https://www.sec.gov/Archives/edgar/data/27996/000002799626000037/dlx-20251231.htm)
  cash flow expense of $24.9m plus $19.7m in nine months of 2026 less
  $17.6m in the corresponding 2025 period. Holding that $27m cost flat
  for the bridge assumes compensation stays comparable after the deals.
- **Model.** The [fixed inputs](../equity/DLX-2026-12-23/inputs.json)
  imply $2,110m × 1.015 = $2,141.65m of first-year sales. The margin
  moves a third of the way from 12.5% to 13%. That gives $271.28m of
  owner earnings before interest, or $163.28m after the modeled $108m.
- **Leases.** The dossier includes about $75m of leases in debt. Paying
  down that liability while leaving debt fixed would charge principal
  twice unless the deduction represents replacement investment. The
  financing comparison below makes no additional principal deduction.
  The 10-Q reports $75.3m of *noncurrent* finance lease liabilities.
  Current amounts sit in accrued liabilities. The model is held fixed.

## What if the cash margin lasts?

For each endpoint and midpoint, let F be guided cash less $27m and any
extra reserve. Use (F + 108) / 2,141.65 for both starting and final
pre-interest margins. Adding $108m restores the model's interest basis.
The evaluator then deducts that amount each year. These margins assume
the same after-tax borrowing cost as the dossier. The guidance alone
cannot establish that assumption.

| Guided cash | After stock pay | Year 1 surplus | Flat margin | Gross/year | Net/year | Entry for 10% net |
|---|---:|---:|---:|---:|---:|---:|
| $200m | $173m | $9.72m | 13.12% | 21.94% | 21.86% | $28.93 |
| $205m | $178m | $14.72m | 13.35% | 23.58% | 23.50% | $30.12 |
| $210m | $183m | $19.72m | 13.59% | 25.18% | 25.10% | $31.30 |

The three-year calculation retains the $21.28 December 21 price, 46.8m
shares, $2,101m debt, $74.9m cash, 1.5% sales growth and 11.4× exit.
Net annual returns include 10 bp on purchase and liquidation. The assumed
index hurdle is 8%. Maintaining a margin through the exit multiple has
far more effect than receiving the same cash just once.

## What the lease figures can establish

The September financing statement shows $13.3m of other outflows without
isolating lease principal. The $51.4m in assets obtained against lease
obligations is noncash. Neither supplies a trailing principal figure.
The 10-K separately reports $1.6m of finance lease financing cash in
2025. Its 2027 payment schedule showed $3.9m before a new facility lease
commenced in June 2026 with $3m due in 2027. These payments include
interest. Use their sum only to size a hypothetical reinvestment reserve.
It is neither an identified principal payment nor an upper bound.

| Illustrative extra first-year reserve used to set the margin | Low net/year | Mid net/year | High net/year |
|---|---:|---:|---:|
| $1.6m historical scale | 21.33% | 22.98% | 24.59% |
| $6.9m payment scale | 19.52% | 21.23% | 22.88% |

At the low end, the flat-margin model reaches 10% net when first-year
after-interest owner cash falls to $140.71m. That leaves $32.29m of
additional recurring cost at year-one scale. To reproduce, multiply
first-year pre-interest earnings by 1 + 1.015 + 12.4 × 1.015², add
cash and subtract debt and three years of interest. Set that equal to
46.8 × 21.28 × 1.10³ × 1.001 / 0.999. A $1,000 move either way
straddled the hurdle. This boundary differs from the $14.72m cushion
against the original first-year model at the midpoint.

## Decision and next disclosure

Selected one leveraged issuer for its high modeled base return. Before
calculation, expect the midpoint after stock pay and lease principal to
miss year one. Require midpoint coverage and a low-end return above 10%
net. Record the missing principal input and the alternative comparisons
before computing them. All alternatives clear both tests. The original
prediction cannot be scored. These are nine related sensitivities and
zero new strategy trials or untouched observations.

At the February report, reconcile actual lease financing, replacement
investment and stock compensation. Separate cash tax timing from durable
operating gains and update Celero, disposal proceeds and borrowing costs.
Keep the original print, leverage and cash checks. The 2025 margin case
and lower exit multiple remain material risks even if 2027 guidance holds.
