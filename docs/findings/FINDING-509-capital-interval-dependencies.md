# Finding 509 — Which capital returns depend on a disputed filing?

**One disputed amount can determine whether a return is printed at all.**
In the synthetic example below, reversing two contradictory amortization
rows changes a reported 75% return to an unavailable one. A second interval
changes profit but displays no return in either order. The last interval
uses neither amount.

## Reproduction

Run from `backend/` in the checkout containing this finding with the project
environment. The command under test was unchanged from `0dcd4a129`.

```sh
PYTHONPATH=. .venv/bin/python ../docs/evidence/FINDING-509/capital_intervals.py
```

The [diagnostic](../evidence/FINDING-509/capital_intervals.py) calls the
published `capital --show-defaults` handler with temporary invented files.
It checks 19 pairs of outputs including unchanged controls. The QF-303
review found that refusing every conflict before selecting years can
also suppress unrelated results. This check maps the current command's
dependencies. It does not install or test the held replacement.

The [capital calculation](FINDING-420-do-the-survivors-earn-on-new-money.md) compares
two capital balances, adding back amortization and impairments **after**
the opening year through the closing year. The profit change uses both
endpoints inclusive of their respective addbacks. The ratio uses 75%
of that change when added capital strictly exceeds 5% of absolute opening
capital. No change to these conventions was tested.

## Which fields changed?

Each column ends in 2043. A means added capital, P means profit change,
and R means the after-tax ratio. A dash means identical outputs. Unless
specified, the two filings are identical except for the order of two
rows with amounts of $1 million and $5 million for the same 2041 fact,
period, form, accession and filing date.

| Disputed amount | From 2040 | From 2041 | From 2042 |
| --- | --- | --- | --- |
| Operating profit or active pretax or interest fallback | — | PR | — |
| Selected amortization, primary or secondary | AR | PR | — |
| Impairment competing with a $3 million alternative | AR | PR | — |
| Opening 2040 amortization | PR | — | — |
| Closing 2043 amortization | APR | APR | APR |
| Amortization with unchanged operating earnings | A | PR | — |
| Zero versus one, closing capital 105 on 100 | AR | P | — |
| Zero versus one, closing capital 103 on 100 | A | P | — |

In the 105 case, the earliest interval has profit growth of 6. Adding
one yields 6 of investment and a return of 4.5 / 6. Adding zero leaves
exactly 5, so the existing rule withholds the ratio. The second interval
starts in the disputed year. The expense changes starting profit but
never enters capital added. Both orders leave that denominator at 5.

## Requirements for a future correction

- Keep the original dates. Dropping the disputed year changes both the
  possible starts and the costs carried across it.
- Track the selected concept before propagating a conflict. Direct profit
  masked both fallback inputs. A filed zero in the first amortization
  concept masked the second. A competing impairment of 6 dominated both
  disputed amounts. The outside year, identical duplicates and a later
  overriding amendment also left these interval fields unchanged.
- Keep uncertainty separate from absence. A missing amortization value
  and a filed zero gave identical numbers but only absence produced a
  warning. Neither is a substitute for a conflict.
- Check numerator and denominator separately, even when both return
  fields are null or a zero numerator hides the denominator change.

Unchanged numbers cannot establish reliable source identity. The
[amortization audit](../adr/ADR-522-capital-amortization-lineage.md)
still needs its own provenance and coverage checks. Independent review
preceded the fixed cases. No real issuer records, historical recalculation,
portfolio, strategy trials, holdout or trading costs were involved. The
annual parser changes remain held. No evidence of alpha follows.
