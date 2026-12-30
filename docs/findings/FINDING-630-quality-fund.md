# FINDING-630 — The quality fund trailed the broad fund in both five-year periods

**30 December 2026.** A hypothetical $100,000 invested at the start of
2016 ended 2025 at **$359,036 in QUAL versus $396,724 in IVV** after
assumed trading costs. Even the most favorable combination of rounding
left QUAL more than $37,000 behind. The persistent advantage required by
[ADR-599](../adr/ADR-599-quality-fund.md) failed in both halves.

## What the funds earned

The [QUAL prospectus](https://www.sec.gov/Archives/edgar/data/1100663/000119312526481984/d168813d497k.htm)
reports 13.64% a year over ten years and 12.72% over five.
The [IVV prospectus](https://www.sec.gov/Archives/edgar/data/1100663/000119312526327930/d113852d497k.htm)
reports 14.78% and 14.39% respectively. Both tables end on 31 December
2025. Both reinvest distributions and reflect any applicable expense
waivers. The prospectuses list annual operating expenses of 0.15% and
0.03% respectively. These current rates cannot explain the historical
gap by themselves and are not deducted again.

| Years | QUAL after costs | IVV after costs | QUAL less IVV | Range from rounding |
|---|---:|---:|---:|---:|
| 2016–25 | $359,036.44 | $396,724.01 | −$37,687.57 | −$38,018.36 to −$37,356.78 |
| 2016–20 | $197,302.97 | $202,557.43 | −$5,254.46 | −$5,517.54 to −$4,991.38 |
| 2021–25 | $181,899.36 | $195,779.21 | −$13,879.85 | −$13,962.98 to −$13,796.72 |

Each row starts fresh with $100,000 per fund. Divide each decade's growth
by its final five years' growth to infer the first half. The low bound
uses the low decade and high final half, with the opposite for the high
bound. These ranges capture rounding alone. Before investor trading costs
the decade ended at $359,180.09 and $396,882.73. Paying 2 bp on purchase
and sale scales both balances equally. Assume no taxes, borrowing or
interim investor trades.

The NAV basis follows from the sole standardized before-tax row and
[Form N-1A, Items 4 and 26(b)(1)](https://www.sec.gov/files/form-n-1a.pdf#page=63)
using dollar investment and ending redemption value. Neither table
explicitly labels the row NAV. Neither discloses a separate investor
sales load or redemption charge. Retail ETF buyers trade at market prices.
Actual spreads, fills and drawdowns are unknown.

## What failed

QUAL selected for higher return on equity, steadier earnings and lower
leverage among large and mid-sized US companies. Its switch to the
sector-neutral mandate followed August 2015, before this window. IVV
tracked US large caps. The funds date to July 2013 and May 2000 respectively.
Their different universes and weights prevent assigning the gap to quality
alone. Neither supplies a gross index return.

One selected pair of survivors and one historical path give no independent
out-of-sample test. This weakens the case for this particular implementation.
It leaves the combined quality/value portfolio and its frozen cohorts
untouched. Close the comparison without a replacement fund or period.

## Receipt

Independent review cleared separation before access and checked arithmetic
separately. SHA-256 at registration and at the two 30 December reads follows.

- ADR-599 `0f6dab59714b3a32edf6ced80710ea4bec2b86a159e913f944018e7c5148e2d1`
- QUAL 0001193125-26-481984 `2bf7896ecf5ee644a19a331ac612918f542c3f5765799dd1cc1274a7a8fb4d90`
- IVV 0001193125-26-327930 `0dd0d1c3b0c7a99330e389cb67c4daf792a90d028642c4a0cc9e6c5061c53c46`
