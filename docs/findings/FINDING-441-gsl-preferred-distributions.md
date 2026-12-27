# FINDING-441 — Global Ship Lease can absorb only 11.3% of the preferred payout in the tighter case

2026-12-26 Pacific · Conditional valuation review · ADR-489, ADR-491

At $42.05, if the full preferred dividend is incremental, common holders' modeled
annual return falls from **10.0564% to 9.5559%** at the tighter exit multiple.
At the published 4× exit it still clears 10%. Both exceed the assumed 8% index
return. Neither measures out-of-sample performance.

## What the filing establishes

The [September 2026 financial statements, Note 11](https://www.sec.gov/Archives/edgar/data/1430725/000114036126043055/ef20085197_ex99-2.htm)
report 4,359,190 depositary shares. Each represents 1/100 of a Series B share.
At $25 per depositary share, redemption principal is $108.97975m, consistent
with the [dossier's](../equity/GSL-2026-12-24/README.md) $109m claim. At 8.75%,
annual distributions are $9.535728m at constant count. These round to $2.384m
for a quarter and $7.152m for nine months, matching the [cash flow statement,
financing activities](https://www.sec.gov/Archives/edgar/data/1430725/000114036126043055/ef20085197_ex99-1.htm).

For nine months the company reported $26.303m of interest and other finance
expense and $17.066m interest income. It allocated $7.152m to preferred
holders **after** $287.039m net income, leaving $279.887m for common.
The dossier gives no numeric reconciliation from these accounts to its $25m
annual after-tax interest charge and 57.5% starting owner margin. The model
has no separate recurring preferred line. A charge could already be embedded.
The calculation bounds that uncertainty.

## Paired calculation

Selected after [FINDING-439](FINDING-439-shortlist-exit-multiples.md) as the
narrowest of its three contraction passes among 14 adjusted candidates.
One issuer, two existing exits, zero new strategy trials. Before calculation,
independent research review and the session log fixed the hypothesis that
a full incremental payout breaks the 10% net hurdle only at the lower exit.
The filing and parent results were already known. No untouched sample,
reranking, replacement, change to the parent or later market observations.

Keep the [December 24 inputs](../equity/GSL-2026-12-24/inputs.json) at revision
`763c18374`. For years t = 1, 2, 3, earnings in millions equal
`772 × 0.96^t × (0.575 − 0.025t)`. At exit multiple M, common value in millions
before sale costs is `V = M × earnings₃ + sum(earnings) − 3 × 25 + 639 − 638 − 109`.
Freeze the lower M at 90% of the implied entry multiple, 0.9 × 3.79561838.
An annual incremental distribution D reduces V by 3D, with no tax shield,
interest on cash or change to operating earnings. With 10 bp at each end,
annual return is `((V − 3D) × 0.999 / (37.5 × 42.05 × 1.001))^(1/3) − 1`.

| Exit | D = 0 | Full D | Annual room at 10% | Room after full D |
|---|---:|---:|---:|---:|
| 4× | 13.4256% | 12.9546% | $67.553m | +$58.017m |
| 3.416057× | 10.0564% | 9.5559% | $1.079m | −$8.457m |

Full distributions use $28.607m over three years, or $0.763 per common
share. Solving for D at 10% gives 708.42% and 11.32% of the payout respectively.
Both zero cases reproduce the parent. ADR-491 repricing crossed 10% on
opposite sides of each break-even amount at ±$1,000 per year.

As an accounting control, exchange $108.97975m of opening cash for removal of
the $109m claim, with zero subsequent payouts. Returns are 13.4259% and
10.0568%. The small differences reflect rounding. This idealized immediate
call ignores notice, accrued dividends and liquidity constraints. Redemption
is discretionary and modeled cash includes credit for ship deposits.

**Next check.** Reconcile the annual report's preferred cash paid against the
specific owner-earnings and financing deductions before relying on the
tighter case. More than $1.079m per year of uncovered payouts would exhaust
its cushion, holding all other inputs fixed. This sensitivity adds no alpha
evidence.
