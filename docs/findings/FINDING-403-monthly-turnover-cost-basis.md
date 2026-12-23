# FINDING-403 — Which wealth base pays the monthly turnover charge?

2026-12-23 UTC · Accounting interpretation for the ADR-480 reviewer

The proposed monthly comparison charges **10 bp of opening wealth per
unit of turnover measured at the close**. A fee of 10 bp on dollars
traded at that close can give a different result. On a complete switch
after a 10% gain, the account retains about 2 bp more wealth than the
cash ledger below. After a 10% loss it retains about 2 bp less.

## Where the difference enters

At `82cfb5e75`, [the account](../../backend/app/research/cross_sectional/preregistered_account.py)
first earns gross return r and divides each holding's new value by
G = 1 + r to get its drifted weight. It then measures one-way turnover T
in those weights and returns r − cT. This follows the additive convention
in [ADR-454 implementation choice 3](../evidence/ADR-454/implementation.md),
inherited by [ADR-480 choice 1](../evidence/ADR-480/implementation.md).
The distinction matters when a month's move precedes the trade.

Normalize opening wealth to one. Charging on the same *nominal* trades
at closing values costs cGT. Coded wealth G − cT therefore exceeds
G(1 − cT) by **cTr**, a signed difference. This first comparison holds
target turnover fixed to isolate the wealth base. It leaves the financing
of the fee unresolved.

For an exact cash ledger, sell the entire old holding for G, pay cG and
spend the proceeds on the new holding X and its purchase fee cX.
Then X = G(1 − c)/(1 + c). The smaller purchase saves 2Gc²/(1 + c)
relative to the nominal calculation. For a sale to cash, only the sale
fee applies and exact wealth is G(1 − c).

## Fixed ledger checks

Independent research review preceded the checks. Use c = 0.001 and
normalize **after** entry. Call `annual_buy_and_hold_returns` with A at
100 on 2000-06-30. On 2001-06-29 either mark A at 90, 100 or 110 and
switch entirely to B at 100, or leave A missing and supply the matching
−10%, 0% or +10% terminal return dated to its last close, with no
remaining position. These are two-row arithmetic fixtures. The initial
−c observation is checked separately and excluded from the comparison.

All six net observations matched r − cT within 1e−14 absolute. The
[ADR-487 trace](../adr/ADR-487-monthly-account-receipt.md) gave T = 2
for each switch and T = 1 for each forced sale. Exact rational checks
confirmed the funding identities and both signs of the nominal difference.

| Trade | Gross move | Coded minus nominal, bp | Coded minus exact, bp |
|---|---:|---:|---:|
| Switch | −10% | −2 | −2.018 |
| Switch | 0% | 0 | −0.020 |
| Switch | +10% | +2 | +1.978 |
| Cash | −10% | −1 | −1.000 |
| Cash | 0% | 0 | 0.000 |
| Cash | +10% | +1 | +1.000 |

## Implication before freeze

For active return the nominal difference is
c(T_book r_book − T_EW r_EW) each month. Equal rates alone do not
cancel it. The receipt's separate gross means and turnover totals
cannot recover the paired products. The outside reviewer should label
the additive convention explicitly before freeze. Any change to funding
would need its own decision before outcomes. No actual magnitude,
direction, verdict change or executable fill is established.

Zero new selections or economic trials. The retrospective GP/A top
fifth versus eligible equal weight remains proposed for July 2011
through June 2026, 180 months at 10 bp one-way on each leg, with
25/50 bp descriptive only. Initial June entry stays outside that window.
The calibrated one-sided p < .05 and all three strict Sharpe conditions
remain required for a lead. No study input, estimator, threshold or
sealed window changed.
