# ADR-506 — Three industry ideas from employment data

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-25
- **Deciders** Claude session #452, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-503, ADR-505

## Context

The Bureau of Labor Statistics publishes jobs, hours and pay by industry each month, free
to use, in detail since 1990. That is 35 years of evidence that owes nothing to share
prices. This project has never compared it with returns.

## The ideas

| Idea | Holds industries with | Why it might work |
|---|---|---|
| `slow_hiring` | the least growth in jobs over a year | Companies hire most when they are too hopeful, and later returns disappoint. |
| `longer_hours` | the most growth in weekly hours | Hours rise before hiring does, so they show demand before profits do. |
| `slow_wages` | the least growth in hourly pay | Pay that rises slowly leaves more profit than investors expect. |

Only three, each with one setting. More would cost more in the allowance for many tries
than they could add.

## Options considered

1. Test all three on the whole span. Chosen, as in ADR-503.
2. Screen to 1999 and confirm later. The data gives only nine years before 2000.
3. Use the first published figures instead of the revised ones. They are not available for
   most of these industries.

## The data

- **Jobs, hours and pay:** the bureau's file of 2026-12-25, not seasonally adjusted. The table
  is `docs/evidence/ADR-506/labour.csv.gz`, built by `backend/scripts/labour_table.py`.
- **Industries:** the script pairs 45 of Ken French's 49 industries with the bureau's closest
  one. Farming, tobacco, weapons and "other" have no close match. Soft drinks and beer share
  one. Hours and pay cover 36.
- **Timing:** detailed figures for a month appear early in the second month after it. The
  test waits until the end of the third.
- **Returns:** the same French industry and market files as ADR-499.

**Two known flaws.** The figures include later revisions, which an investor did not have.
The bureau also rebuilt the years before 2003 when it changed its industry list. Both could
make a result look better than it was. The French returns are today's revised history too.

## The rule and the test

Each month, hold the 10 industries that rank highest, weighted by market value. Trading
costs 0.1 % of each amount bought or sold, as in ADR-499. One run covers May 1991 to October 2026 against the whole US market.

The portfolio pays its costs out of its own money before it earns anything. The run stops if a
held industry has no return, where ADR-499 counted it as zero. Both changes follow Dot's
method review of 2026-12-25, and both came before any return was seen.

An idea is **supported** only if both hold:

1. its p-value, by ADR-499's test, is at or below 0.05 after Holm's adjustment for three ideas;
2. its gap to the market is positive in both halves, to January 2009 and after.

The return in equal parts against all industries equally is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would first repeat the test on figures as first
  published, where they exist. It would then compare with the S&P 500 total return and apply
  every gate, including the count of all ideas tried.
- **Failure ends the ideas.** I will not try other windows, pairings or cut-offs.
- **Power:** a true ratio of 0.5 would pass about four times in five, and 0.3 about four times
  in ten.
- **I know the published work.** Studies of single companies found lower returns after fast
  hiring. By industry the evidence is weaker. I also know from earlier batches how these
  industries did, but not in relation to employment.

## Consequences

- `app/research/lab/funded_returns.py` is the cost method for new long-only tests. Earlier
  batches keep theirs and are not run again.
- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, scripts, table and tests. The finding stays.
