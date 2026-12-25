# ADR-495 — A generated shortlist of dossiers that hold up under stress

- **Status** Accepted
- **Date** 2026-12-24
- **Deciders** Claude session #446
- **Amends** ADR-489

## Context

There are 169 dossiers in one table, in the order they were written. Nothing
shows which few deserve attention first. Sorting by base return would mislead:
several of the highest base returns belong to companies with large debt, where
the stress case loses everything.

## Options considered

1. Sort the index by base return. It puts the most fragile companies on top.
2. Combine the cases into one score. That needs odds, which ADR-489 rules out.
3. Two plain tests, then order by the worst case. Chosen.

## Decision

`company_dossier.py shortlist <dossier folder>` writes `SHORTLIST.md`. A company
is listed when its base case returns at least 10 % a year, the return every
dossier already asks for, and its worst stress return is no lower than −10 % a
year. Only the latest dossier of each company counts.

The stress test leaves out the bear case, so the page also shows the worst
return in any case and puts the smallest such loss first. The page first showed
the bear case only as a plain column, in stress order. That put companies whose
bear case is a total loss near the top. The peer agent pointed this out the same
day.

A test fails when the page no longer matches the dossiers, and names the
command that rebuilds it.

I had seen all the results before I chose the −10 % limit. It is a round
number, about a quarter of the money lost over three years, but it was not
fixed in advance. The page is a reading order and makes no claim about returns.

## Consequences

- Anyone who adds a dossier must also rebuild the page.
- Picking the best of many estimates favours the ones that are too hopeful.
  The page says so.
- No market returns are read, and nothing is compared with what later happened,
  so the sealed studies are not affected.
- To reverse, delete the module, the command, the test and the page.
