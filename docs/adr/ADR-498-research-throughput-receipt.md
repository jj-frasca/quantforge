# ADR-498 — Count new ideas apart from repeated tests

- **Status** Accepted
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25

## Context

Joe wants many new hypotheses tested each day, with an honest count. The hunts
commit their results, but nothing says how many of those tests are new. "595
new experiments" can mean 595 new record IDs for settings that were tested the
day before.

## Options considered

1. Add counters to the hunt jobs. This changes running workflows, and it cannot
   describe past runs.
2. Report from the working copy of the pool. A later run overwrites it, so the
   figures could not be checked again.
3. Read a hunt's commit and its parent from git, and compare them. Chosen.

## Decision

`scripts/research_throughput.py COMMIT` writes one receipt for one hunt commit.
It reads git only. It changes no pool, gate, schedule or paper book. Panel pools are
read through their own store (ADR-473), so a damaged pool gives no receipt.

The receipt keeps these counts apart, because adding them up would overstate
the work:

- strategy families, and which of them the parent pool had never seen;
- experiments, one for each symbol or panel;
- finalist rows, one for each family's best setting;
- settings tested, which is what the trial count grows by;
- finalists already seen for the same symbol or panel.

It lists each requested symbol without a result, counts every failed check, and
says whether each graduate is a repeat and where it stands in the paper book.

## Consequences

- "Seen before" covers only the runs the parent pool still keeps, about five for
  each symbol. A setting dropped long ago would look new.
- The receipt names what the stored records cannot show: broker fills, a
  comparison with the S&P 500, and why a symbol gave no result.
- To reverse, delete the module, the script and the saved receipts.
