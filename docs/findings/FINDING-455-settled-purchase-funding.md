# FINDING-455 — A dividend claim can leave a purchase unfunded

A synthetic account had **$999.10 in equity and only $899.10 available**
at the start of the dividend credit session. Buying 100 shares at $9
with a 10 bp fee required $900.90. The purchase failed by $1.80.
It succeeded at the next close with no change in price.

| June 2024 fixture, after close | Units | Settled units | Available next session | Sale claim | Dividend claim | Equity |
|---|---:|---:|---:|---:|---:|---:|
| 3 · Buy at $10 | 100 | 0 | 0 | 0 | 0 | 1,000.00 |
| 4 · Purchase settles | 100 | 100 | 0 | 0 | 0 | 1,000.00 |
| 5 · Sell at $9 on ex-date | 0 | 0 | 0 | 899.10 | 100 | 999.10 |
| 6 · Sale settles | 0 | 0 | 899.10 | 0 | 100 | 999.10 |
| 7 · Dividend credited after trading | 0 | 0 | 999.10 | 0 | 0 | 999.10 |
| 10 · Repurchase at $9 | 100 | 0 | 98.20 | 0 | 0 | 998.20 |
| 11 · Purchase settles | 100 | 100 | 98.20 | 0 | 0 | 998.20 |

Start with $1,001. The $1 dividend offsets the $1 price drop per share.
The remaining change in equity is exactly the three fees of $1, $0.90
and $0.90. The table shows the funded path only. No failed order
contributes units, fees or cash. Sale and dividend settlement transfer
claims into cash without changing equity.

The [audit](../../backend/app/research/benchmarks/funding.py) uses the
[dividend ledger](../../backend/app/research/benchmarks/dividends.py)
and requires separate settlement evidence. Run
`uv run pytest tests/unit/test_settled_funding.py` from `backend/`.
The generated paths check each equity change against prior units times
the price change, plus income earned, less trading costs.

[ADR-521](../adr/ADR-521-settled-purchase-funding.md) fixes this
conservative convention. Actual accounts may allow earlier reuse.
The audit assumes complete raw marks, event and trade records. It
cannot establish them, trade adjusted returns or infer missing credits.
No market observations, broker access, strategy trials or alpha evidence.
