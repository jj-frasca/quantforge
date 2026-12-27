# FINDING-447 — A missing benchmark close can reverse the comparison

**A strategy that appeared to beat a funded index proxy by 1.996 percentage
points actually lagged it by 1.996 points on the complete synthetic path.**
The discrepancy comes entirely from one missing closing observation.
It establishes a measurement risk. No historical result was inspected or
reclassified.

## The comparison

[ADR-519](../adr/ADR-519-monthly-benchmark-endpoints.md) fixed the example
before calculation. Use three consecutive synthetic monthly marks. Start
both sleeves at 100, leave both flat for the first interval and end the
strategy at 102. The benchmark's penultimate print is 100 and its actual
final close is 104. Invest once, charge 10 bp on purchases and sales,
and liquidate after the second interval. Cash earns zero.

| Input | Gross return | Net return | Strategy net less funded proxy |
|---|---:|---:|---:|
| Strategy | 2.0000% | 1.7962% | — |
| Benchmark with last close omitted | 0.0000% | −0.1998% | +1.9960 pp |
| Benchmark with scheduled close | 4.0000% | 3.7922% | −1.9960 pp |

For each sleeve the terminal wealth factor equals the price ratio times
0.999 / 1.001. Against the **gross** index the correctly measured net
strategy gap is −2.2038 points. A funded proxy assumes symmetric costs.
Neither figure establishes that an index could be traded directly.

## How the date slipped

[The existing monthly helper](../../backend/app/research/lab/sp500.py)
groups the supplied observations and takes the last available value.
It has no independent closing calendar. In the incomplete example it
reports a flat last month. A final evaluation timestamp alone also cannot
show whether an earlier observation arrived by its own reporting deadline.

The [prospective comparison](../../backend/app/research/benchmarks/monthly.py)
requires one opening and each consecutive monthly close on the same
declared UTC grid. A delivery after its individual cutoff is refused even
if the final evaluation happens much later. Both funded sleeves use
[ADR-516](../adr/ADR-516-scheduled-holding-period.md), preserving drift
between decisions and including the final sale in the last interval.

The caller must supply an independently checked exchange calendar, source
permissions, vintage, gross distribution treatment, currency, strategy
payoffs and causal decisions. A wrongly declared calendar can still pass.
No existing batch or frozen account is changed.

## Verification

From `backend/`, run `uv run pytest tests/unit/test_monthly_benchmark.py`.
The tests exercise partial months, a skipped month, shifted instants, late
and premature delivery, an early close and a daylight-saving change.
The [NYSE holiday schedule](https://ir.theice.com/press/news-details/2023/NYSE-Group-Announces-2024-2025-and-2026-Holiday-and-Early-Closings-Calendar/default.aspx)
also supplies a month ending on Thursday because Friday was closed.
The test accepts March 28, 2024 and rejects a March 29 substitute.
Identical buy-and-hold sleeves match at every endpoint on generated paths.

No market observations, selection trials or untouched evaluation. This
improves future measurement only. The next prerequisite is a rights-cleared
gross total-return benchmark with documented month-end delivery times.
