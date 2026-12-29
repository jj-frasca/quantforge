# FINDING-406 — Progress Software's cash conversion hurdle

**For the January 19 review, look for a bridge to $264 million of recurring
annual owner earnings before interest.** At the December 21 price of $29.52,
the published base case clears a 10% annual hurdle by just $14.77 million
of annual cash generation. A permanent shortfall of 1.17 percentage points
of sales would use up that cushion. By contrast, doubling the assumed
one-time MOVEit payment from $50 million to $100 million still leaves a
modeled 13.03% annual return after trading costs.

This is a sensitivity of the [December 23 dossier](../equity/PRGS-2026-12-23/README.md).
Its view stays **wait for results**. The litigation amount is unknown. The
dossier still calls for review on a settlement above about $100 million. A valuation
break-even cannot say when a legal development changes business risk.

## What to check in January

Reconcile the first full-year outlook including Domo to cash from operations,
less capital spending and stock compensation, plus after-tax interest. Check
whether a working-capital release or acquisition timing made cash conversion
look temporarily strong. Count recurring integration and restructuring
cash costs once, even when already in operating cash flow. Separate any one-off payment already modeled in claims.
An adjusted operating margin or a revenue guide alone cannot answer this.

With the other inputs fixed, annual cash generation below $263.53 million
misses the required return. Below $256.66 million it also misses the assumed
index return. If the filings cannot support a normalized bridge, leave the
comparison unresolved. New debt, cash, interest or share figures would need
a new dated assessment. Do not retrofit the December inputs.

## Two independent ways to lose the return advantage

| Assumed net annual hurdle | Minimum annual earnings before interest | Margin on $1,265m sales | Annual shortfall to equality | Extra claim to equality | Total claim at equality |
|---|---:|---:|---:|---:|---:|
| 8% index assumption | $256.66m | 20.29% | $21.64m | $279.10m | $329.10m |
| 10% required | $263.53m | 20.83% | $14.77m | $190.54m | $240.54m |

Read each row one shock at a time. A recurring dollar reduces three years
of accumulated cash and the exit valuation by another $9.90. A one-time
dollar reduces cash once. The recurring shock starts immediately and lasts
through exit. A temporary working-capital build that reverses before exit
would have a different effect.

## Reproduction

The session 13 ledger fixed this check after seeing the published scenarios
and before calculation, with independent research review. The hypothesis
was that less than 1.5 points of sustained margin loss erases the 10% hurdle
while $50m of additional claims alone does not. Both predictions hold.
At exactly 1.5 points the model earns 8.78% a year.

Use the [base inputs](../equity/PRGS-2026-12-23/inputs.json) at d34848e99.
Keep the assumed 42m shares flat, charge stock compensation, hold debt and
after-tax interest fixed, accumulate cash without interest and retain the
9.9× exit multiple. All money below is in millions except the share price.
Apply an illustrative 10 bp on purchase and again on sale, with no taxes
on investor returns. Both hurdle rates are treated as net. The original
dossier excludes these trading costs.

```text
E = 1,265 × 0.22 = 278.30
V = 9.9 × E + 3 × (E − 64) + 126 − 1,630 − 50 = 1,844.07
B(h) = V − 42 × 29.52 × 1.001 × (1 + h)^3 / 0.999
extra claim = B(h)
annual shortfall = B(h) / (3 + 9.9)
```

The unshocked net annual return is 14.07%. For each hurdle and shock,
forward evaluation with ADR-489's `evaluate` matched the target within
1e−10 in annual return. For the recurring check, subtract the shortfall
divided by sales from **both** current and final margins. For the claim
check, add the extra amount to the base claim alone. In each case a $10,000
smaller shock cleared the hurdle and a $10,000 larger shock missed it.

One previously published company selected for its upcoming post-acquisition
review and leverage. No new market observations, untouched evaluation
period, strategy trials or probabilities. The assumed 8% is a comparison
point, with no realized S&P 500 performance or evidence of alpha.
