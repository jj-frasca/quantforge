# Finding 487 — Blackbaud's buyback can lift cash per share, but the loan spread matters twice

**Accretion is conditional.** With the [dossier's](../equity/BLKB-2026-12-23/README.md)
5.6% financing assumption and a 24.5% tax benefit, a move from pricing level
IV to II lifts modeled annual owner cash per share by 5.23%. Without a tax
benefit the same move reduces it by 2.06%. Neither the future floating
rate nor the actual reset level is established by the purchase disclosure.

## Match the financing and shares

The [December 1 8-K](https://www.sec.gov/Archives/edgar/data/1280058/000128005826000035/blkb-20261201.htm) reports an eight-million-share purchase
and approximately $414m drawn for it. The resulting $633m revolving balance
implies about $219m immediately before, $6.8m below September. The reported
$67m of capacity is consistent with the $700m commitment. Do not attribute
the intervening balance change to the purchase.

Hold the [September 10-Q](https://www.sec.gov/Archives/edgar/data/1280058/000128005826000032/blkb-20260930.htm)
balances fixed for the comparison. Of $1,046.494m face debt, $225.8m
revolving and $755m term are subject to the grid. The model therefore
moves unused commitments from $474.2m to $60.2m. The October 26 count
was 44.978875m shares. Keeping the dossier's implied 0.521125m dilution
allowance fixed gives 45.5m before and 37.5m after. These are modeled
denominators, separate from reported weighted-average shares.

## Compare annual run rates

The [credit agreement](https://www.sec.gov/Archives/edgar/data/1280058/000128005824000037/blkbq1202410-qexx101.htm)
defines Applicable Margin and covers interest and fees in §§4.2–4.3.
The margin resets quarterly after compliance reporting and applies to
existing credit too. Benchmark swaps on $700m at September do not remove
the leverage spread. Keep their effect inside the starting rate. The
[annual report](https://www.sec.gov/Archives/edgar/data/1280058/000128005826000006/blkb-20251231.htm) gives the rate alternatives in Note 9.

Use $1,176m × 18% = $211.68m pre-interest owner cash. Treat 5.6% as an
effective annual cost before a tier change on both old debt and the draw,
excluding unused fees. It approximates September's blended 5.63%, which
included swaps. September's revolver alone was 6.09%. This is a sensitivity,
not a new loan quote. Hold benchmark and hedge effects fixed within each
path. Starting both IV and VI at 5.6% implies different residual benchmark
assumptions across paths. No new hedge is assumed on the draw. For dollar
SOFR pricing, use 365/360 on quoted margin changes and commitment fees.
The daily SOFR zero floor does not bind at the assumed positive implied
benchmark. No contractual cap on that benchmark is assumed.

For starting and ending fee rates f and g and spread increase d, in
decimal units, annual pretax costs in USD millions are

- Before purchase B = 1,046.494 × 0.056 + 474.2 × f × 365/360.
- Increment D = 414 × 0.056 + (1,394.8 × d + 60.2 × g − 474.2 × f) × 365/360.

For tax benefit t, initial annual cash per share P = (211.68 − B × (1 − t))
/ 45.5. Accretion requires D × (1 − t) strictly below 8 × P.
At level IV the pretax break-even increment is $38.781m with the benefit,
$26.703m without. Amounts below use unrounded inputs.

| Pricing path | SOFR margin, bp | Unused fee, bp | D, $m | Per share at 24.5% | Per share at zero |
|---|---:|---:|---:|---:|---:|
| IV unchanged | 162.5 → 162.5 | 25 → 25 | 22.135 | 3.660 → 3.995 | 3.338 → 3.460 |
| IV to II | 162.5 → 212.5 | 25 → 37.5 | 29.282 | 3.660 → 3.851 | 3.338 → 3.269 |
| VI to I | 137.5 → 250 | 25 → 50 | 38.197 | 3.660 → 3.672 | 3.338 → 3.031 |

The intermediate path illustrates crossing 3× leverage from above 2×
and below 2.5×. The last row spans grid endpoints without claiming this
draw alone could move leverage that far. Neither row identifies the
lender's actual calculation. The reset need not coincide with closing.

Independent research review preceded this one selected leverage diagnostic.
No allowance for principal, one-time fees, excise tax, refinancing, swap
expiry or deployment of cash saved. This run rate cannot establish value
creation or debt capacity. No untouched period, strategy trial, trading
costs or after-cost alpha evidence. Check the next debt note for actual
balances, pricing, hedge exposure and borrowing costs before relying on
the uplift. Published assumptions and frozen studies stay unchanged.
