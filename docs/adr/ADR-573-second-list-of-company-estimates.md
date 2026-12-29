# ADR-573 — Check ADR-507's answer on the company pages it does not contain

- **Status** Accepted; frozen before the first month it measures
- **Date** 2026-12-29
- **Deciders** Claude session #461, on Joe's directions of 2026-12-23 and 2026-12-25
- **Relates to** ADR-489, ADR-507, ADR-527

## Context

ADR-507 froze the estimates for 347 companies on 25 December and will test whether they rank later returns. Another 82 pages
were published after that list, up to 28 December. ADR-507 allows them to be frozen as a second list with their
own record. After 31 December it would be too late, because the pages would then have seen some of the
returns.

A single test can pass by luck, even with honest limits. The same question on other companies is the simplest check of that.

## Options considered

1. **Add the 82 to ADR-507.** Refused: a frozen list does not change.
2. **A second test that can pass on its own.** Refused: two chances to pass would break ADR-507's 5 %.
3. **A repeat that counts only if ADR-507 passes.** Chosen.
4. **Do nothing.** The 82 estimates would never be checked against returns.

## What is frozen

`docs/evidence/ADR-573/forecasts.csv` holds the 82 companies in ADR-507's layout, made by the same code. Together
the two lists hold every company with a page today, each once. Three of the 82 are on the shortlist. None is in the sealed studies of ADR-418, ADR-442
or ADR-448, and a test checks that.

## The test

**Question:** does the base return rank these 82 companies' monthly returns, as ADR-507 asks of its own list?

- **One look,** after December 2029, once ADR-507 has had its three. It covers the same 36 months, January 2027 to December
  2029, with ADR-507's measure and its allowance for months that move together.
- **It passes** only if ADR-507's ranking passed at one of its looks and the p-value here is at or below 0.05.
- **A company that stops trading** is recorded with its last month and its real final return, as in ADR-507. The look stops if one is missing without
  a record, or if a month has fewer than 40 companies.

## What a result would mean

- **ADR-507 passes and this passes:** the pages rank companies in two separate lists. That is much stronger than one.
- **ADR-507 passes and this does not:** the first result stands, but it was not repeated. The power below says how much that means.
- **ADR-507 does not pass:** the figure is reported here and decides nothing.

**Eighty-two companies are few.** I simulated the test with independent months. I assume that the monthly correlation varies by
about 0.14, which I have not measured:

| Real average correlation | Passes after 12 months | After 36 months |
|---|---|---|
| None | 2 % | 2 % |
| 0.03 | 10 % | 23 % |
| 0.05 | 20 % | 53 % |
| 0.08 | 42 % | 91 % |

That is why there is one late look instead of early ones. As far as I know, good published signals reach about 0.02 to 0.05, so a real but
ordinary skill would often be missed.

**The two lists are not fully independent.** The same author wrote both with the same habits, and both live through the same markets.
A mistake shared by all pages would show in both.

## Rules for the look

- ADR-507's rules for the source of returns, for sealed studies and for not testing parts of the list hold here too.
- Later corrections and new pages do not enter. The code changes only to fix a fault found before the look.
- No opening price is needed, because only monthly returns are ranked.

## Consequences

- No gate, threshold, schedule or paper book changes, and no order follows from any result.
- To reverse, do not take the look. The frozen file stays.
