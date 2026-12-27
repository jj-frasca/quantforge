# FINDING-444 — Repeating a portfolio decision can create a trade

**On a synthetic reversal, resetting the weights at the intermediate mark
adds 12.4376 percentage points of net return versus holding fixed units.**
No signal changed. A daily valuation system that repeats quarterly target
weights on each day can therefore measure a different strategy.

## Fixed example

[ADR-516](../adr/ADR-516-scheduled-holding-period.md) fixed the comparison
after independent review. Start with $10,000, split equally across two
assets. One doubles and then halves. The other is flat. Both accounts stay
fully invested until the final sale. Charge 10 bp per dollar bought or
sold and fund costs from the account. Neither holds cash between trades.

| Policy | Gross return | Net return | Purchases plus sales | Fees | Worst drawdown |
|---|---:|---:|---:|---:|---:|
| Buy once | 0.0000% | −0.1998% | $19,980.02 | $19.98 | −33.4000% |
| Restore 50/50 at the middle mark | 12.5000% | 12.2378% | $26,220.03 | $26.22 | −25.1000% |

The initial investment is $10,000 / 1.001. At the intermediate close
the winner is worth twice the other position. Equalizing them trades
$4,995.00 in total because the sale and purchase together equal the
difference between their values. Deducting the fee leaves $14,980.02.
Those reset positions lose 25% together in the last interval before sale.
The fixed units instead return to their initial values before sale.
The difference exceeds the specified ten points on this path. Continued
gains in the winner could favor fixed units.

## Implementation and limits

Use `scheduled_period` in
[funded_period.py](../../backend/app/research/lab/funded_period.py) for
independently specified trade dates and marks. An explicit zero position
can sell, a hold carries marked dollars, and a missing scheduled instruction
fails. The original `funded_period` still trades at each opening.
Use an independently declared schedule for each benchmark on the same
valuation calendar. The caller must establish when decisions were known.

From `backend/` run
`uv run pytest tests/unit/test_scheduled_period.py tests/unit/test_funded_period.py tests/unit/test_funded_returns.py`.
Checks include ADR-417 fixed units, an independently calculated cash-funded
switch, unchanged targets after drift, missing held returns and a changed
last payoff that leaves earlier marks and the last trade unchanged.

Zero market observations, zero strategy trials and no out-of-sample claim.
This supplies a holding convention for future comparisons. It leaves the
historical point-in-time score and security return requirements unresolved.
