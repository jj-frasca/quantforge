# Finding 482 — Crocs cannot self-fund the trailing buyback pace and 2029 maturities at flat owner cash

## Decision and scope

Keep zero future repurchases in the [December 23 dossier](../equity/CROX-2026-12-23/README.md).
Even granting all September cash, maintaining the trailing pace leaves a $630.15m
gap by March 15, 2029. This tests the financing of a possible share-count tailwind.
The dossier assumes refinancing. This stress removes it and makes no claim
about management plans or market access.

Precommitted in the W53 S1 log after independent review, with rounded cash,
repurchases, refund and 2029 debts already known. One issuer selected for the
small spread between cash generation and buybacks. Compare unchanged spending
with the smallest constant annual cut that keeps every balance nonnegative,
starting September 30, 2026 through December 31, 2029. Flat ACT/365 flows,
no new financing, all cash available with zero reserve versus none, trailing
cash versus removing the gross refund once from the annual base at fixed tax.
Historical diagnostic only. No untouched sample, security returns, transaction
cost estimate, strategy trial or change to the alpha case.

## Rebuild the annual amounts

USD millions from the consolidated cash flow statements in the
[FY25 10-K](https://www.sec.gov/Archives/edgar/data/1334036/000133403626000006/crox-20251231.htm) and
[September 2026 10-Q](https://www.sec.gov/Archives/edgar/data/1334036/000133403626000060/crox-20260930.htm). Outflows shown positive.

| Item | FY25 | + 9M26 | − 9M25 | Trailing |
|---|---:|---:|---:|---:|
| Operating cash | 710.431 | 561.189 | 457.901 | 813.719 |
| Property, equipment and software | 51.231 | 53.615 | 45.120 | 59.726 |
| Share compensation | 36.701 | 36.496 | 28.512 | 44.685 |
| Repurchases including excise tax paid | 582.320 | 506.194 | 402.153 | 686.361 |

Annual owner cash C is 709.308 after interest, investment and an economic
allowance for dilution. B is 686.361 from financing cash flows, excluding
award withholding. Use cash paid to avoid differences in excise accruals.
The 10-Q's tariff discussion reports about 67 received including interest.
Removing it gives C of 642.308. Leave opening cash intact. No second interest
charge, future refund, incremental tax settlement or interest savings assumed.

## Principal schedule and limits

September face debt of 1,313 comprises Term Loan B of 500, notes of 350 each
due in 2029 and 2031, and 113 drawn on the revolver. Use the 10-K borrowings
note's stated February 17, 2029 term maturity and the 10-Q's March 15, 2029
note date. Give the borrower maximum time by placing all remaining term
principal at maturity. The [original agreement §2.21](https://www.sec.gov/Archives/edgar/data/1334036/000133403622000014/exhibit101.htm)
allows prior payments to reduce installments. The [refinancing](https://www.sec.gov/Archives/edgar/data/1334036/000133403624000025/crox123123ex1012-2024refin.htm)
and unchanged 500 balance since December 2025 do not establish a future
installment ledger. Earlier payments could tighten interim funding and
cannot improve the March balance at fixed flows.

The [December 9 amendment](https://www.sec.gov/Archives/edgar/data/1334036/000133403626000061/crox-20261209.htm) extends the revolver to December 9,
2031 subject to [Exhibit 10.1's expiration and liquidity definitions](https://www.sec.gov/Archives/edgar/data/1334036/000133403626000061/seventhamendmentto2ndarcre.htm).
On December 14, 2028, 91 days before note maturity, unrestricted cash plus
unused commitments must cover the assumed outstanding 350 notes plus 150.
Holding September usage fixed, 1,500 less 113 drawn and 0.6 letters of credit
leaves 1,386.4, sufficient even without cash. Assume commitments remain intact.
Count no facility capacity as cash. Actual usage and covenant compliance can
change. Neither the revolver nor the 2031 notes are retired in this window.

## Funding result

For opening cash A and cumulative principal P, the uncut balance is
A + (C − B) × t − P. Take the maximum of zero and B − C + (P − A) / t
across elapsed days 806, 871, 897 and 1,188 divided by 365, with P of
0, 500, 850 and 850 respectively. Amounts below in USD millions.

| C | A | Feb 17 uncut | Mar 15 uncut | Dec 31 2029 uncut | Annual cut | Remaining annual pace |
|---:|---:|---:|---:|---:|---:|---:|
| 709.308 | 163.457 | −281.78 | −630.15 | −611.86 | 256.42 | 429.95 |
| 709.308 | 0 | −445.24 | −793.61 | −775.31 | 322.93 | 363.43 |
| 642.308 | 163.457 | −441.67 | −794.80 | −829.93 | 323.42 | 362.95 |
| 642.308 | 0 | −605.12 | −958.26 | −993.38 | 389.93 | 296.43 |

March binds for the constant cut in every case, even when the uncut deficit
continues to grow afterward. The most favorable cut is 37.36%. These are
optimistic minimum reductions under the stated timing assumptions. Owner cash
charges noncash compensation and smooths seasonal working capital, so this
is no prediction of bank balances or default. Revisit with the next annual
filing's actual principal schedule, new drawings and realized refund cash
before crediting sustained share shrinkage.
