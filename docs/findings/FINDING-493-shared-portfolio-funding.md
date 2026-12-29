# Finding 493 — A replacement purchase needs $490.49 more than separate funding checks show

Three individual security paths each passed with $1,001. One account
holding them needed **$1,491.49** if it bought the replacement on the
sale date or the settlement date. Waiting one more session brought the
requirement back to $1,001. This is an accounting example with invented
prices and explicit settlement instructions.

## Why settlement matters

[ADR-525](../adr/ADR-525-shared-portfolio-funding.md) fixed the paths
before implementation. With all shares at $10 and costs of 10 bp per
trade side, the first two purchases consume $500.50 each. Monday's
cash is exhausted. A Wednesday sale creates a $499.50 claim. It becomes
available after Thursday's trading. Buying 49 replacement shares requires
$490.49 including fees. B's position stays untouched.

| June 2024 close | Action on the feasible $1,001 path | Cash for next session | Sale claim | Holdings value | Equity |
|---|---|---:|---:|---:|---:|
| Mon 3 | Buy 50 A and 50 B | 0 | 0 | 1,000 | 1,000 |
| Tue 4 | Both purchases settle | 0 | 0 | 1,000 | 1,000 |
| Wed 5 | Sell A | 0 | 499.50 | 500 | 999.50 |
| Thu 6 | Sale settles | 499.50 | 0 | 500 | 999.50 |
| Fri 7 | Buy 49 C | 9.01 | 0 | 990 | 999.01 |

C remains unsettled. Total fees of $1.99 explain the decline in equity.
Settlement transfers claims into available cash without creating income.
The rejected Wednesday and Thursday schedules are independent alternatives.
They do not create failed orders in the Friday path.

## Use in a later portfolio evaluation

The [funding audit](../../backend/app/research/benchmarks/funding.py)
accepts one fixed path per share class and one opening cash balance.
Call `audit_portfolio_funding` with the predeclared capital. Its
companion `minimum_opening_cash` diagnoses the fixed path after the
fact. Increasing capital or delaying trades after observing a shortfall
would change the strategy and its comparison with the benchmark.

[Tests](../../backend/tests/unit/test_portfolio_funding.py) cover
cross-class receipts, unknown settlement, inventory delivery and
one-cent shortfalls. The audit inherits ADR-521's conservative timing
and assumes complete, separately verified prices and events. It cannot
supply missing source rights or demonstrate actual execution. No market
inputs, strategy trial, untouched return period or new alpha evidence.
