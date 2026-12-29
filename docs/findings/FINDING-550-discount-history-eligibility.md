# Finding 550 — Discount histories differ between the portfolio and its peers

[ADR-549](../adr/ADR-549-closed-end-fund-discounts.md) requires twelve
months of discounts. In a controlled example a fund with **no prior
discounts** gets half the widest-discount portfolio. Both strategies
ranking changes from the usual discount give it zero weight. Yet the
equal-weight comparison for each assigns it 10%.

This is a source-level discrepancy. In a later coverage check, the
[study author](FINDING-544-no-lead-from-closed-end-fund-discounts.md)
reports complete histories for all 36,861 eligible fund-months and
unchanged selections across all 176 months. This diagnostic did not
access those tables or independently verify the count. The original
protocol, code and one-time result remain frozen.

## Fixed comparison

Use ten invented funds A through J. Each tracks the equity hedge exactly
in its reported asset values, has a complete 36-month history of value
returns and trades $500,000 a day. The first decision has no incumbents.
All prior discounts are 5% where present. Current discounts range from
20% for A to 11% for J in one-point steps. Vary only A's observations.

Require the complete case to buy A and B, with ten eligible peers.
With A missing the current observation or all twelve prior observations,
require nine eligible funds and only B selected under the existing
integer fifth rule. Both missing cases avoid any ambiguity over whether
the current month counts toward twelve.

| A's data | Check reports | Widest | Relative | Relative hedged | All three peer sets |
| --- | ---: | --- | --- | --- | --- |
| Complete | 10 | A, B | A, B | A, B | A–J |
| No prior year | 10 | A, B | B | B | A–J |
| No current discount | 10 | B | B | B | B–J |

The first missing case changes both membership and the number of
positions. A comparison with all ten can credit selection for an
exposure that the relative strategy could never choose. The direction
of any return difference is unknown. The peer comparison is descriptive.
The widest strategy's own weights can change independently of that
comparison.

## Why the sets diverge

The [check command](../../backend/scripts/fund_discounts.py) samples
months using trading volume and regression coverage. It requires no
discount for those counts. The [selection code](../../backend/app/research/lab/fund_discounts.py)
adds a current discount. Only the relative scores subtract the shifted
twelve-month average. Missing averages fall out during ranking, after
the population for the equal-weight comparison has been defined.

A future protocol should define one dated eligibility mask for each
decision and apply it to the count, ranking and corresponding peers.
Require the history specified by the protocol before sizing the fifth.
An upstream file could already enforce this condition. That requires
independent evidence of the input construction, including missing
observations. Do not rerun the historical screen to find out.

## Reproduce without market data

From `backend/` in the checkout containing this finding, against the
source at `0a87d4989`, run the [diagnostic](../evidence/FINDING-550/discount_eligibility.py).

```sh
PYTHONPATH=. .venv/bin/python ../docs/evidence/FINDING-550/discount_eligibility.py
```

The default checks the observed matrix. Add `--require-conformance`
to test the stated eligibility requirement. It exits unsuccessfully
for both missing cases on the audited version. Readers are replaced
with invented tables. The diagnostic intercepts portfolio weights
before funding, uses placeholders to reach the next call and stops
before scoring. No market input, strategy trial, holdout, fee change,
historical performance calculation or promotion was involved.
