# FINDING-446 — Trading costs erase the narrow lead from industry rate sensitivity

**Reject the rule.** From January 2000 to October 2026, it compounded at
10.09% a year after costs versus 8.42% for the broad market. Simply
holding the eligible industries equally returned 10.26% with a smaller
drawdown. In the earlier window the rule trailed the market after costs.
All six statistical comparisons failed.

## One new setting

[ADR-518](../adr/ADR-518-industry-short-rate-sensitivity.md) and the tested
runner were published at `28d523cc8` before the sole attempt. The mechanism
was delayed adjustment to changing funding costs. Each quarter, estimate
how each industry's return moved with changes in the monthly bill return
after controlling for the market. Use 60 months ending two full months
before the holding period. Hold ten industries favored by the direction
of the preceding six-month change, or all eligible industries equally
if the change was zero. No timing of overall equity exposure.

The [ledger](IDEA-LEDGER.md) now contains **139 ideas, 179 settings and
zero leads**. The rule adds one of each of the first two. Both periods
were familiar from earlier research and were opened together once.
The later period tests chronological stability on revised history.
It cannot establish untouched out-of-sample performance.

## What a starting dollar earned

Each window starts independently. Gross and net columns show terminal
wealth per starting dollar. Annual rates compound. All three accounts
averaged 100% invested, paid 10 bp per dollar bought or sold, and sold
at the end. Trading and fees are cumulative dollars per starting dollar,
so they grow with the account. Drawdown includes the trade and sale marks.

| Period and account | Gross $ | Net $ | Gross annual | Net annual | Traded $ | Fees $ | Drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1975–99 rule | 59.059 | 53.843 | 17.72% | 17.29% | 1,495.75 | 1.4957 | −31.77% |
| Equal industries | 49.921 | 49.558 | 16.93% | 16.90% | 128.83 | 0.1288 | −31.57% |
| Broad US market | 56.548 | 56.435 | 17.52% | 17.51% | 57.49 | 0.0575 | −29.85% |
| 2000–Oct 2026 rule | 14.301 | 13.185 | 10.42% | 10.09% | 298.87 | 0.2989 | −61.09% |
| Equal industries | 13.869 | 13.748 | 10.30% | 10.26% | 43.96 | 0.0440 | −52.01% |
| Broad US market | 8.766 | 8.749 | 8.43% | 8.42% | 9.76 | 0.0098 | −50.31% |

Before costs, the rule beat the early market by 20.44 basis points a
year and late equal weighting by 12.61. After costs those differences
were −22.07 and −17.19 basis points. Fees also reduce the capital available
to earn later returns. The late drawdown exceeded equal weighting's by
9.08 percentage points.

## Paired comparisons

Annual arithmetic differences are twelve times the mean monthly net
difference. Compound differences subtract annual growth rates. Both
are in percentage points per year. Pooling retains the sale and restart
at the boundary. The two windows have 300 and 322 monthly observations.

| Period | Control | Arithmetic | Compound | HAC t | One-sided p |
|---|---|---:|---:|---:|---:|
| Early | Market | +0.248 | −0.221 | 0.160 | 0.44083 |
| Early | Equal | +0.542 | +0.388 | 0.469 | 0.32824 |
| Late | Market | +2.047 | +1.670 | 1.240 | 0.12258 |
| Late | Equal | +0.211 | −0.172 | 0.167 | 0.43767 |
| Pooled | Market | +1.179 | +0.792 | 1.013 | 0.16626 |
| Pooled | Equal | +0.371 | +0.090 | 0.439 | 0.33623 |

The larger p exceeded the limit in every period (0.01 early, 0.05 late,
0.05 / 179 pooled). The [aggregate receipt](../evidence/FINDING-446/result.json)
records lags 23, 24 and 33, with 200,000 simulated null series per length.
Independent checks reconciled the receipt's compound rates, fees, pooled
differences and decisions without rerunning the strategy.

## Limits and disposition

These are [French library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
research portfolios with revised inputs and assumed trading costs.
The bill proxy is rounded and its source changed in June 2024.
The broad market differs from the S&P 500. No matched S&P test,
PBO, DSR or walk-forward admission was earned. **Close this idea.**
No replacement window, retuned exposure, paper promotion or raw data
publication. A future distinct selection study should retain a funded
equal-weight control alongside the required investable benchmark.
