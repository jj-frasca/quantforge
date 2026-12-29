# FINDING-448 — Selling on the ex-date does not erase the dividend

**Using record-date closing positions doubles the apparent dividend
income in this example, from $100 to $200.** The correct account shows
a $100 claim after the first sale, then a $100 cash credit a week later.
The payment creates no second income.

## Three published calendar examples, one synthetic book

[Nasdaq's May 17, 2024 alert](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2024-29)
describes the transition from two-day to one-day settlement. Its regular
ex-date examples span Memorial Day. May 28 was the transition day and
had no scheduled ex-dividend trading under the notice. The example
below uses the notice's date pairs directly. It assumes three separate
$1 ordinary distributions on one hypothetical class, all credited May 30.
Neither payouts nor positions describe an actual security.

| May 2024 record date | Ex-date | Last close before ex-date | Entitled units | Record-date closing units |
|---|---|---|---:|---:|
| 24 | 23 | 22 | 100 | 100 |
| 28 | 24 | 23 | 0 | 0 |
| 29 | 29 | 28 | 0 | 100 |

Close with 100 units on May 22, sell on May 23, buy on May 24, sell on
May 28, buy on May 29 and sell on May 30. The May 23 sale retains the
first dividend. The May 29 purchase earns no dividend that went ex
that same day. A record-date closing-position shortcut awards it anyway.
The $100 error meets [ADR-520](../adr/ADR-520-dividend-entitlements.md)'s
predeclared threshold. No universal direction of error follows.

## Consequence for portfolio measurement

At a May 29 cutoff the ledger has earned $100 and received nothing. The
claim contributes to wealth but cannot fund a purchase. At the May 30
close it has received $100 and has no outstanding claim, even though no
shares remain. An announced payment date by itself cannot release cash.
The [ledger](../../backend/app/research/benchmarks/dividends.py) recognizes
a non-session credit at the next observed session close. It reports
past-due amounts as a subset of outstanding claims.

The share basis, trading sessions and actual credits need independent
verification. Apply only to unadjusted shares with no intervening split,
special distribution, due bill or opening claim. Combining these amounts
with an adjusted return would count the income twice. No ADR-477 or
ADR-479 series changed. There are no prices, investment costs, strategy
trials, untouched sample or market performance claims here.

From `backend/`, run `uv run pytest tests/unit/test_dividend_entitlements.py`.
Generated positions check that cumulative gross income equals cash received
plus outstanding claims at every mark. A future cash-funded portfolio test
must also account separately for its trade settlement and reinvestment rules.
