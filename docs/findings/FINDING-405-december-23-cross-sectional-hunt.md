# FINDING-405 — December 23 cross-sectional production review

**No new lead.** None of the 13 price-only families beat the equal-weight
universe on the scheduled hunt's paired walk-forward measure. Only momentum
had a positive mean window Sharpe, +0.209 against +1.228. The overall
finalist cleared positive holdout Sharpe, PBO and stability but failed
the benchmark, deflated Sharpe and minimum track record. No graduate.

## Scope fixed before inspecting the append

This is a descriptive audit of an existing publication. The run had already
finished. Its success and file growth were known. The session 13 ledger and
independent research review fixed two checks before opening the rows.

1. Require one fresh ID after an unchanged ordered history, prior maximum
   plus all current configurations, common PBO and paired ADR-321 geometry.
2. Expect no price-only family to beat equal weight after modeled turnover
   costs. Any strictly positive unrounded difference falsifies this. Include
   every key from the no-map registry exactly once. Missing, nonfinite or
   unpaired evidence makes the comparison inconclusive. Select no winner.

No new searches, market observations, economic trials or untouched windows.
Repeated production hunts reuse history. The 13 comparisons share dates
and assets. There is no independence assumption or significance test.

## Reproduction and accounting

[Scheduled run 51387915026](https://github.com/jj-frasca/quantforge/actions/runs/51387915026)
succeeded on attempt 1 at 3b3282025823b38e3ba9789d17cdaa26cc84d640.
Read the JSON arrays at that parent and 0bdb1344badc931281b5731cfef84e88678417e4
from Git, path `data/cross_sectional_pool.json`. Blob IDs start with
226bd580 and 50ff1cfe. Parsed parent equals the first 49 of 50 rows.
All IDs are distinct. Validate the last row with CrossSectionalExperiment.
Its ID is 22d80be7-7106-479c-8bcc-0e1b64033c9d.

The maximum prior is 5,967. Summing n_evaluated_configs gives 126 price
configurations plus three each for static value, quality and quality-value.
All 135 count toward the new lifetime 6,102 (ADR-046). All 16 summaries
carry PBO 0.0 (ADR-104). This checks persisted consistency only. It cannot
reconstruct the whole candidate matrix or count unrecorded attempts.

## Paired evidence

The 51-name panel has 2,812 search rows and a separate 702-row holdout
(maximum of 252 and the integer part of 20% of 3,514). ADR-321 method
`family-walk-forward-equal-weight-continuation-v1` uses five expanding
splits. Zero-based test starts are 468, 936, 1,404, 1,872 and 2,340.
The first four tests have 468 rows each and the last has 472. The gate
reads the tail for the overall finalist only. The table uses no tail rows.

Subtract walk_forward_hold_sharpe (1.2281014834206272) from each
walk_forward_oos_sharpe before rounding. Each score averages annualized
window Sharpes equally. The difference is neither an information ratio
nor a return spread.

| Registry key | Configs | Mean Sharpe | Minus EW |
|---|---:|---:|---:|
| xs_52w_high | 9 | −0.841 | −2.069 |
| xs_alpha19 | 9 | −1.515 | −2.743 |
| xs_alpha34 | 9 | −3.850 | −5.078 |
| xs_alpha4 | 9 | −2.227 | −3.455 |
| xs_alpha9 | 9 | −4.200 | −5.428 |
| xs_composite | 9 | −1.178 | −2.407 |
| xs_decay_reversal | 9 | −1.312 | −2.540 |
| xs_low_volatility | 9 | −1.108 | −2.336 |
| xs_momentum | 18 | +0.209 | −1.020 |
| xs_residual_momentum | 9 | −0.555 | −1.783 |
| xs_reversal | 9 | −1.476 | −2.704 |
| xs_risk_adjusted_momentum | 9 | −0.159 | −1.387 |
| xs_short_term_reversal_1m | 9 | −0.620 | −1.848 |

The scheduled script takes the hunt default of 10 bp per unit of absolute
target-weight change. The engine lags weights one row. The comparator
averages asset returns daily without an extra turnover charge. Neither
switching between selected configurations nor borrow and financing are
reconciled here. Training selects within each family. The overall choice
uses the whole search sample. Compact summaries cannot recover trades,
gross returns, drawdowns or individual windows.

Dollar-neutral legs and long-only EW have different market exposure.
This cannot isolate stock selection, establish an executable account or
measure S&P 500 outperformance. Static score maps cannot answer the dated
long-only combined-score question (ADR-142). The paper and equity blobs
did not change between eab45b1de and 6fccf664f. No new paper result follows.

Keep the gate unchanged. The next direct combined-score comparison is
the already sealed ADR-418 evaluation in its February 11 UTC window under
its designated owner. No early look or repeat of this publication.
