# FINDING-439 — How much of the shortlist depends on the exit price?

**Twelve of the 14 corrected cases still clear both hurdles without
multiple expansion. Only three clear them when the exit multiple is
capped at 90% of the implied opening multiple.** The second cap leaves
Robert Half's model unchanged. The remaining two are H&R Block and
Global Ship Lease. These are sensitivities of selected estimates, with
no observed shareholder returns or new investment recommendations.

## What changed at each step

The [published reading order](../equity/SHORTLIST.md) at
`763c18374c60292b59982248092655b497c8a42b` covers 410 ticker symbols
from 411 dated folders, using the latest per symbol. Of these, 41 clear the original gross base and stress rules. Of those, 38 have
a corrected comparison and 14 clear both rules after the recorded
adjustments. Keep all 14, including any marginal misses after fees.

| Cumulative restriction | Both hurdles met | What explains the change |
|---|---:|---|
| Published corrected cases | 14 | Gross figures at the original prices |
| Fund entry and sale at 10 bp each | 13 | Bright Horizons' worst stress falls to −10.026% |
| Also cap the base exit at the opening multiple | 12 | Movado needs 10.44× versus an implied 8.87× |
| Tighten that cap to 90% of opening | 3 | Nine more lose the required annual return |

The two hurdles are at least 10% annual base return and at least −10%
in every separate stress case. Apply fees to both. Keep stress-file
assumptions fixed as the base cap changes. ADR-495 excludes the primary
bear case from this particular test. A pass gives no floor on losses.

## All 14 cases

Multiples are times pre-interest owner earnings. Room equals the implied
opening multiple minus the multiple required for 10% net. Annual percentages
use the dossier's three years and include both fees. The last column is
the worst corrected separate stress. Compare unrounded values.

| Symbol | Opening | Original exit | Needed | Room | Fees only | No expansion | 90% cap | Stress |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [ASO](../equity/ASO-2026-12-23/README.md) | 13.52 | 13.00 | 12.43 | 1.09 | 11.45% | 11.45% | 9.31% | −6.11% |
| [BFAM](../equity/BFAM-2026-12-23/README.md) | 13.19 | 12.90 | 12.25 | 0.94 | 12.27% | 12.27% | 8.62% | −10.03% |
| [CROX](../equity/CROX-2026-12-23/README.md) | 12.87 | 12.87 | 12.51 | 0.36 | 10.95% | 10.95% | 7.44% | 3.91% |
| [FAF](../equity/FAF-2026-12-24/README.md) | 9.70 | 10.00 | 9.27 | 0.43 | 12.53% | 11.49% | 8.03% | −5.31% |
| [GNTX](../equity/GNTX-2026-12-23/README.md) | 10.27 | 10.30 | 9.76 | 0.51 | 11.46% | 11.39% | 8.55% | −4.28% |
| [GSL](../equity/GSL-2026-12-24/README.md) | 3.80 | 4.00 | 3.41 | 0.39 | 13.43% | 12.27% | 10.06% | −8.43% |
| [HLNE](../equity/HLNE-2026-12-24/README.md) | 13.11 | 12.80 | 12.63 | 0.48 | 10.36% | 10.36% | 8.21% | −7.40% |
| [HRB](../equity/HRB-2026-12-23/README.md) | 9.73 | 9.40 | 8.48 | 1.25 | 13.29% | 13.29% | 11.01% | −3.14% |
| [LOPE](../equity/LOPE-2026-12-23/README.md) | 11.21 | 11.20 | 10.60 | 0.61 | 11.54% | 11.54% | 8.65% | −7.96% |
| [LZB](../equity/LZB-2026-12-23/README.md) | 9.78 | 9.80 | 9.69 | 0.09 | 10.26% | 10.21% | 7.88% | −5.23% |
| [MOV](../equity/MOV-2026-12-24/README.md) | 8.87 | 11.00 | 10.44 | −1.57 | 11.03% | 6.98% | 5.21% | −8.12% |
| [POOL](../equity/POOL-2026-12-23/README.md) | 19.41 | 19.40 | 19.08 | 0.32 | 10.59% | 10.59% | 6.88% | −5.74% |
| [PRGS](../equity/PRGS-2026-12-23/README.md) | 10.04 | 9.90 | 9.22 | 0.82 | 14.07% | 14.07% | 8.88% | −8.37% |
| [RHI](../equity/RHI-2026-12-23/README.md) | 26.77 | 14.00 | 13.46 | 13.31 | 11.15% | 11.15% | 11.15% | −8.26% |

- **Movado** illustrates the risk of assuming a higher price for the same
  earnings. Holding its multiple flat takes the annual return below the
  assumed 8% index hurdle.
- **Global Ship Lease** clears 10% by only about six basis points under
  the tighter cap. Vessel replacement and charter economics need separate
  review. That small difference is well within plausible modeling error.
- **Robert Half** starts on a 2.2% margin. Depressed starting earnings
  mechanically raise the opening multiple. Even 90% of it exceeds the
  original 14× exit. The important variable is the earnings recovery.
- **H&R Block** still needs sustained cash generation. The dated balance
  sheet is seasonal. The arithmetic cannot justify a constant level of
  available cash throughout a tax season.

## Calculation and interpretation

Apply the [recorded corrections](../adr/ADR-497-apply-measured-corrections-together.md)
to every relevant input and the existing margin fade to the base only.
Use the lower of the original base exit and the specified cap. A cap
never raises a multiple. The second cap is relative to opening, so the
decline from the original exit can be smaller or larger than 10%.

    opening = (price × shares + debt + base claims − cash)
              / (starting revenue × corrected starting margin)
    retained = cash − debt − base claims + sum of owner earnings
               − 3 × after-tax annual interest
    needed = (price × shares × 1.001 / 0.999 × 1.10³ − retained)
             / year-three owner earnings

Opening is a valuation implied by the dossier, including modeled claims
and cash. It may differ materially from a quoted market multiple.
The fixed test asked whether fewer than seven clear the tighter cap,
counting unavailable cases as potential passes. All 14 were measurable,
and three passed. The result supports sensitivity to valuation changes.
It does not estimate how often multiples fall.

The comparison was specified after seeing the public shortlist and before
computing the caps. The original selection cutoffs were chosen with the
dossiers in view. These are dependent comparisons, zero new strategy trials
and zero untouched observations. The original prices differ by date. The calculation uses three model
years even where a starting balance sheet predates the price. For instance,
H&R Block starts in June and uses a December quote. Its return is not a
date-matched investor return.
No new price, forecast record, benchmark series or sealed outcome entered.
No change to the shortlist, paper book or forward studies follows.

Reproduce from `backend/` with
`PYTHONPATH=. uv run python ../docs/evidence/FINDING-439/runner.py`.
The [runner](../evidence/FINDING-439/runner.py) extracts only the pinned
public equity directory from Git and prints [the calculations](../evidence/FINDING-439/result.json).
Use the evaluator at the pinned revision. Last-place differences can occur
across math libraries. The next review should test H&R Block's cash
availability across the tax cycle before relying on that margin of safety.
