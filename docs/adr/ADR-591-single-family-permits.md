# ADR-591 — Do building permits improve a forecast of single-family starts?

**Accepted for development, 30 December 2026, before release retrieval.**
Director clearance 11:05 UTC. Independent review required complete original
editions, unique forward months, and ties kept in the denominator.

## Decision

A permit often precedes excavation. Does current growth in permits give a
better early estimate of demand for single-family construction than simply
carrying forward the latest growth in starts? Test one rule for the whole
US, without choosing regions, fitting a lag or selecting a cycle.

Use only the [Census/HUD New Residential Construction archive](https://www.census.gov/construction/nrc/data/releases.html).
All 71 monthly labels from January 2006 through November 2011 were located
before extraction. For April 2009 remove only the stray f before https in
the archive link. Require that same official edition. Keep dates, source
URLs, hashes and attributed statistics under the [Census public use statement](https://www.census.gov/about/policies/citation.html).

The [permit frame](https://www.census.gov/construction/bps/methodology.html)
changed in January 2004 and the [starts sample](https://www.census.gov/construction/soc/methodology.html)
in January 2005. Start in January 2006 so that both sides of the annual
comparisons use those designs. The window ends before any 2012 release.

1. For each of 69 origin reference months, January 2006 through September
   2011 inclusive, use the initial release for that month. Require an
   unambiguous release date and time in the following month. The target
   is the first calendar month starting strictly after that release.
   Require exactly March 2006 through November 2011 once each, with
   each target's own initial issue in the following month by 31 December
   2011. Later publications never replace an origin or change its forecast.
2. Extract national privately owned one-unit housing authorized by
   building permits and one-unit housing started, seasonally adjusted annual
   rates in thousands. Use the current month and the same month a year
   earlier printed in that issue. For the final two issues only starts
   are needed. Require positive prior levels and compatible definitions.
   Stop unscored on missing data, conflicting editions, timing failure,
   noncomparable definitions or a duplicate target. No substitutions.
3. Growth in percentage points is 100 × (current / year-earlier − 1).
   Predict target starts growth with origin permit growth. Persistence
   predicts it with origin starts growth. Score absolute error in percentage
   points using exact ratios of printed levels before rounding. Require
   strictly lower mean error AND at least 35 strict paired wins in 69.
   Ties stay in the count. Publish all pairs and have arithmetic checked
   independently. No significance claim from overlapping annual changes.
4. One operating hypothesis, one comparison, zero investment trials, fees
   or market outcomes. No later releases, holdings or price data. Any
   further period needs separate approval and review. ADR-018 and ADR-036
   financial requirements remain unchanged.

## Alternatives and reversal

A revised time series could improve alignment using information published
after the forecast. A regression could fit the housing crisis. Neither
would address the fixed real-time question. Permit estimates also enter
the construction survey's weights, while starts include areas without
permits. Even a pass could reflect measurement rather than an independent
demand signal. Retire by keeping the full receipt and taking no further
action. Nothing in production changes.
