# ADR-440: Add revenue including assessed tax as a fallback revenue tag

- **Status:** Accepted (no separate implementation review: a one-line tag addition whose per-tag scope review is in FINDING-364)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 373 under standing autonomy
- **Trigger:** FINDING-364 ADR_WARRANTED
- **Related:** FINDING-364, FINDING-361, ADR-017, ADR-436, ADR-438, ADR-421

## Context

FINDING-364 took a census of the 407 stale pool rows outside the roster. 213 of them (52%)
file newer annual revenue under a tag that `_REVENUE_TAGS` does not list. 170 of those use
`RevenueFromContractWithCustomerIncludingAssessedTax`: the ASC 606 total-revenue concept with
sales and excise taxes included. Its sibling, the "Excluding" variant, is the first listed
tag. Filers that collect excise or sales taxes, such as tobacco, fuel, alcohol and telecom,
report this variant. Without it, their history stops at the last year they used a listed
tag, and ADR-436 withholds their value score.

The census's other qualifying tags failed the per-tag scope review in FINDING-364:
pro-forma acquisition revenue, discontinued-operations revenue, and accrued sales
commissions.

## Decision

Append `RevenueFromContractWithCustomerIncludingAssessedTax` to the end of `_REVENUE_TAGS`.
Under ADR-438, the whole series comes from one tag, and a later tag wins only by reaching a
strictly later fiscal year. A filer that is current under a listed tag is therefore
unaffected.

## Alternatives considered

- **Insert it before `Revenues`.** Rejected. It would change the tie-break for filers that are
  current under both tags, without evidence that this is better.
- **Also add the bank, utility and discontinued-operations tags.** Rejected for now. Each
  needs its own scope argument; for example, `RevenuesNetOfInterestExpense` is net of interest
  expense, and discontinued-operations revenue is not continuing revenue.

## Consequences

- **Positive:** up to about 170 stale issuers regain a current history and a value score, for
  example CABO, FUL, ENS and TPB.
- **Scope:** revenue including excise taxes exceeds the excluding variant by the tax amount,
  which is material for tobacco and fuel. Within one issuer's history the tag is consistent,
  because ADR-438 never mixes tags. Across issuers, P/S and gross margin are on a slightly
  larger revenue base. That is the same kind of cross-issuer difference `Revenues` already
  introduces.
- **ADR-421 (`anchored_fundamentals`)** reads `_REVENUE_TAGS` first-match within one anchor
  filing. Appending a tag changes that only for an anchor filing that has none of the three
  earlier tags. Such a filing previously produced no revenue, and now produces the
  including-tax value.
- **Unchanged:** no `POLICY_PATHS` file is touched.
- **Pre-stated deployment expectation:**
  - Between 100 and 170 rows newly carry `RevenueFromContractWithCustomerIncludingAssessedTax`
    as their stored revenue tag.
  - The number of stale-flagged rows falls by a similar amount.
  - No row whose stored revenue tag was a listed tag before deployment switches to the new
    tag with the same or a lower fiscal year.

## How to reverse

Remove the tag from `_REVENUE_TAGS`, delete `test_revenue_including_assessed_tax.py`, and
re-sweep.
