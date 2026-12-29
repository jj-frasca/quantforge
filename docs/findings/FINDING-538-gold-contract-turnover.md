# Finding 538 — A steady gold position can require 24 trades a year

The December 29 design note proposes a gold position equal to 25% of
the account, charging 0.1% of each amount traded. For a full year held
through twelve contract replacements, **roll trades alone cost 60 basis
points of account value** at those terms. Counting only changes between
zero and 25% misses the replacements. This review concerns the proposed
first-contract futures leg. It does not measure any strategy's returns.

## Which contract is held?

[CME's calculation guide](https://www.cmegroup.com/market-data/files/understanding-the-price-series.pdf)
lists two gold series. Tables 1 and 2 give January 4, 2010 as the
start for both. Neither establishes coverage back to the proposed
September 2001 start. Tables 4–6 describe different schedules.

| Published convention | Replacements in a full cycle | Sides traded | Annual fee on account |
| --- | ---: | ---: | ---: |
| GCCP1, front month | 12 | 24 | 60 bp |
| GCCPA, active contract | 5 | 10 | 25 bp |

The front schedule changes delivery month every month. The active
schedule uses February, April, June, August and December contracts.
December's holding of the following February contract continues into
January. The active schedule is a control for the meaning of “front”,
not a proposed substitute. [CME's series description](https://www.cmegroup.com/market-data/cme-group-continuous-price-series.html)
places the front switch two business days before expiry. A data vendor
can use a different rule.

Each replacement closes one contract and opens another. At exactly
25% notional on each leg, 2 × 0.25 × 0.001 costs five basis points
of account value per switch. This illustration omits entries and exits,
drift, rounding, variation margin funding and other costs. It assumes
the position stays on. When a signal turns off at the roll, charge the
actual close without inventing a new opening trade.

## A change of quote can look like a gain

Suppose the old contract is unchanged at 100 until sold. The new one
is bought at 103 and remains at 103. Each position earns zero before
costs. Dividing 103 by 100 would report a fictitious 3% gain, or
**75 bp** on the account. Subtracting a roll fee would still leave
that error. A downward step can create the opposite error.

[CME's settlement arithmetic](https://www.cmegroup.com/clearing/files/CME-Money-Calculations-Futures-and-Options.pdf#page=1)
marks each position from its own previous settlement or execution.
Use the same contract on both ends of each holding interval. At a
switch, retain both contract identifiers, execution times, prices,
multipliers and quantities. Verify how an adjusted series treats
the switch before using it for either signals or payoffs.

Separately identify futures gains, collateral income and borrowing.
Subtracting bills from an already excess-return series can charge
financing twice. Reconcile the actual cash borrowed, margin liquidity
and collateral yield before interpreting any spread. A physical fixing
requires a separate funding and custody account.

Only public methodology and invented arithmetic were used. No vendor
series, permitted history, first-public timing or trading eligibility
was established. No new trial, protocol, holdout look or recalculation
was performed. The next check is the proposed source's documented
contract mapping and adjustment method, before any performance claim.
