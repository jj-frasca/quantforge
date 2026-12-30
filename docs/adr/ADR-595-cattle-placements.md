# ADR-595 — Do cattle placements improve a forecast of marketings?

**Accepted for one development comparison, 30 December 2026.** Director
clearance at 13:20 UTC, integer rule confirmed at 14:35 UTC. Independent
research review approved the timing, printed indexes and paired decision
before retrieval. The director saw some marketings in search excerpts.
The proposed window and lag preceded that exposure. Treat the whole panel
as historical development. There is no untouched validation claim.

## Decision

Cattle entering feedlots take months to reach slaughter weight. Use five
months within the [NASS survey's feeding horizon](https://www.nass.usda.gov/surveys/guide-to-nass-surveys/cattle-on-feed)
to test whether placements improve on carrying forward marketing growth.
A useful forecast could inform a meat processor's supply assumptions.
Marketings track shipments for slaughter, not realized processor volumes,
margins or stock returns.

Use the [USDA NASS Cattle on Feed archive](https://esmis.nal.usda.gov/publication/cattle-feed)
and only federal statistical tables under [NAL's public use policy](https://www.nal.usda.gov/web-policies-and-important-links).
Retrieve dated original text sequentially without credentials, retain issue
links, SHA-256 hashes, release dates, necessary national facts and calculations.
Credit the National Agricultural Library, Agricultural Research Service, USDA.
No third-party assets. Stop unscored on uncertain rights or edition identity.

1. Use all 60 monthly issues from January 2014 through December 2018, five
   calendar years between shutdown disruptions. A scheduling notice such as
   10 December 2018 is not an issue. Verify the two June 2018 archive entries
   by internal release date and correction notices. Require an identifiable
   first report. Never substitute a later update, revised series or other month.
2. Use the US table for feedlots with capacity of 1,000 head or more. Require
   each report to cover the immediately preceding month. Take its printed
   integer percentages of the same month a year earlier minus 100. Use gross
   placements, not net placements, and marketings, excluding other disappearance.
   Never recalculate growth from levels. Stop on missing or incompatible facts.
3. Origins are January 2014 through July 2018 issues. At end of the actual
   US Eastern release day predict marketing growth five reference months
   forward using placement growth. Persistence predicts it with current
   marketing growth. Require the release before the target month starts.
   December 2013 predicts May 2014, through June 2018 predicting November
   2018. Require all 55 distinct targets from their own first reports in June
   2014 through December 2018. The last five issues supply only marketings.
4. Compare exact absolute errors in percentage points. Require both a strictly
   lower mean absolute error and more strict wins than losses. Keep ties in
   all 55, report the paired counts and errors and check them independently.
   Feeding times vary and annual comparisons share observations. No independent
   trials assumption, confidence claim, lag search, weighting or fitted rule.

## Alternatives and reversal

A distributed lag could fit this cycle. A revised series could hide first-report
error. Reject both. One operating comparison, no investment trials, exposures,
financing, transaction costs or matched market returns. ADR-018 and ADR-036
remain binding. Retire on failure. Even a pass only nominates a forecast for
separate review. No later observations, redraw or investment use.
