# ADR-600 — Should a history of misses move a forecast to the low end?

**Accepted December 30, 2026 Pacific, before scoring.** Independent design
review and director clearance on December 31 at 00:20 UTC.

## Decision before calculating errors

A company can issue optimistic guidance repeatedly. Its own miss history
may tell us when a conservative estimate improves on the midpoint.
Evaluate one concrete action from FINDING-627, using the low endpoint.
A lower value than that, a fitted haircut or a new threshold would add
choices after seeing the same evidence. Do not try them.

One retrospective operating forecast comparison, one fixed policy and
one baseline. No stock strategy, trading expense, financing, tax on
investments or change to the idea ledger. Published historical outcomes
and issuer selection were already seen. There is no untouched holdout.

## Inputs and sequence

Use only the published guidance tables behind FINDING-626, FINDING-627
and FINDING-628. Keep the 17 firms and metrics in the last finding,
excluding Deluxe as its pooling script does. Keep every available
2019–25 pair, including pandemic years, acquisitions and named adjustments.
For Pool subtract the option tax effect in the forecast from both bounds
and use the outcome excluding that effect. No new filing or replacement
observation. Stop on duplicate issuer-years or inverted
bounds. Exclude incomplete or incompatible pairs and nonpositive midpoints explicitly.

For each issuer and each target year 2024 and 2025, use at least five
earlier pairs beginning in 2019. Require a published pair for the target.
Identify exclusions by year. Assume the prior result was available with
the new year's guidance, as in a joint fourth-quarter release. The
tables do not establish announcement order for every observation.
This is an ordering by fiscal year, without a verified live timestamp.

1. On earlier pairs only, compute actual divided by midpoint minus one.
   Flag when its median is strictly below −5% **or** more than half the
   results fell strictly below their corresponding low endpoints.
2. Use the new low when flagged and the new midpoint otherwise. Compare
   with always using the new midpoint. For each estimate divide the
   absolute error by that same positive new midpoint.
3. Average across eligible firms equally each year. Include unchanged
   decisions. Record warnings, actual changes, wins, losses, equal errors
   after changes and unchanged decisions. Use exact arithmetic to decide.
4. Require strictly lower mean error in **each** year. Equality fails.
   The years share issuers and history. Report no significance test or
   investment inference. Close after this one comparison regardless of sign.

A pass would justify considering a separately reviewed prospective check
only. No dossier edits, future result access or change to ADR-507 or
ADR-527. Withdraw before the calculation if inputs fail their checks.
Afterward preserve the result.

## Input identity

Use the 113 published pairs at commit 314ba83c3. The SHA-256 digests
of the three forecasts.csv files in finding order are

- 626 `b1e80e2e4f73d5b3a43da5509d7eda7dedb13549c94780feb91c62714ab52eb2`
- 627 `e675f690b8e161e375ac2e7d3dd2280232added245cf17b6c9b95f9be1c40c8a`
- 628 `1a099f7c21a5f782bc63570bc0e54f4872d39b290db37e4492229271bb461b26`
