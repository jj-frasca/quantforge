# ADR-456: ADR-455's membership snapshot is the last revision at or before the formation close

- **Status:** Accepted (data policy only; no run). Supersedes ADR-455 §1's cutoff time only.
- **Date:** 2026-12-10 (UTC)
- **Deciders:** Autonomous session 383 under standing autonomy
- **Related:** ADR-454 §1/§4 (formation at the last NYSE close on or before 30 June), ADR-455
  (membership source), `docs/evidence/ADR-454/wikipedia-revisions.json`, outcome-free ops review
  QF-ADR455-CLOSE-BOUNDARY-01 (`~/claude-work/DOT_OPERATIONS_CURRENT.md`, 2026-12-10)

## Context

ADR-455 §1 takes, for formation year y, the last page revision at or before y-06-30T23:59:59Z.
ADR-454 forms at the last NYSE close on or before 30 June. The two instants differ, and when the
revision falls between them the roster contains edits made after the formation close. A check of
the 15 pins against each year's formation close (16:00 New York = 20:00 UTC in June) found two:

| Year | Formation close (UTC) | Old pin | Old pin time | Effect |
|---|---|---|---|---|
| 2012 | 2012-06-29 20:00 | 500104048 | 2012-06-30 22:17 | MNST in, SLE out |
| 2014 | 2014-06-30 20:00 | 615063327 | 2014-06-30 20:23 | AMG in, FRX out |

Look-ahead here is a property of **when the page was edited**, not of when S&P's change took
effect: a roster that contains any edit made after the formation close uses information that
did not exist, in that source, at formation. Both old pins do. Their content shows why the
edit-time rule is the right test. The 2014 edit applies a change effective after the 30 June
close (AMG for FRX), so it puts a non-member into the formation roster. The 2012 edit applies a
change effective after the 28 June close (MNST for SLE), so its roster happens to match the
index at the 29 June formation, but only because the page was edited late. The S&P notices are
cited in the ops review: [2014](https://press.spglobal.com/2014-06-24-Affiliated-Managers-Group-Set-to-Join-S-P-500-LaSalle-Hotel-Properties-Rayonier-Advanced-Materials-TimkenSteel-Belden-to-Join-the-S-P-MidCap-400-Others-to-Join-S-P-SmallCap-600),
[2012](https://press.spglobal.com/2012-06-21-S-P-Indices-Announces-Changes-to-U-S-Indices).
They are cited, not archived, and play no part in the rule.

## Decision

1. **Cutoff.** For formation year y, the snapshot is the last revision whose timestamp (whole
   seconds, as the MediaWiki API returns it) is at or before the scheduled close of ADR-454's
   formation session, 16:00 America/New_York, converted to UTC (20:00:00Z in every late June,
   which is always EDT; a revision stamped exactly 20:00:00Z is included). The formation
   session comes from ADR-454's session calendar (the NYSE trading days in the price input);
   no formation day in 2011–2025 is an early close. Everything else in ADR-455 is unchanged: the pin by revision id and SHA-256, the
   parse rules, the count check, §3's lag rule, §4/§5's 2 % limits, and no reconstruction from
   the changes table or from S&P notices.
2. **Re-pinned years.** Only 2012 and 2014 change, because every other pin already precedes its
   formation close (so no later revision before that close can exist):
   - 2012: revision 498154602 (2012-06-18 10:18 UTC), 500 tickers, SHA-256 `3cf90b60…1256`.
   - 2014: revision 614647412 (2014-06-27 15:33 UTC), 501 tickers, SHA-256 `40c83a68…7c5a`.
   Each differs from the old pin by exactly one ticker (2012: SLE instead of MNST; 2014: FRX
   instead of AMG). Both new tickers are already in the 2011–13 CIK map, and every 2014 row
   carries a CIK. "Last" is checkable: the next revision of the page in each year has the new
   pin as its parent and is stamped after the close (2012: 500104048 at 2012-06-30 22:17:41Z;
   2014: 615060849 at 2014-06-30 20:01:10Z). Both are recorded as `next_revision` in
   `wikipedia-revisions.json`.
3. **Known consequence (a stated limit, accepted before any outcome).** In 2012 the new roster
   holds Sara Lee, which S&P removed effective after the 28 June close according to the S&P
   notice cited in the ops review (the issuer then traded as Hillshire Brands under the same
   CIK), and lacks Monster Beverage, which the page later listed in its place. This is
   ADR-455 §3's lag limit applied as written: "a name removed in the gap stays in" and "a name
   added in the gap waits a year". This is the one known case (0.2 % of 2012's roster); lag
   errors in other years have not been checked and are not claimed to be zero. Sara Lee's
   ticker changed to HSH around the spin-off, so its formation price is looked up by issuer
   (CIK 0000023666 → the security that issuer has trading at the formation close), not by the
   old ticker. A price adapter that cannot make that mapping counts the row as unpriced under
   ADR-455 §4, which is the fail-closed outcome.
4. **The converse limit, added to ADR-455 §3's list.** S&P announces changes days before they
   take effect, and editors often apply them on announcement. A page edited before the close can
   therefore already show a change that takes effect after it, so the snapshot can run *ahead*
   of the index as well as behind it. This rule does not remove that error; it is a stated
   limit of the same kind as the lag, and not measured.

## Alternatives considered

- **Keep ADR-455's 23:59:59Z cutoff.** Rejected: it admits edits made after the formation
  close, which is look-ahead in 2014 and could be in any year.
- **Correct individual rosters from S&P press releases.** Rejected for the same reason ADR-455
  rejected patching: corrections found by sampling leave unsampled years in the old state, and
  the official-notice archive was not audited for completeness.
- **A cutoff at the previous day's close.** Rejected: it lengthens the lag in every year and
  removes no look-ahead that the at-close rule leaves in.

## Consequences and reversal

The roster for every formation now uses only page states that existed at or before the
formation close. The 2012 and 2014 pins in `wikipedia-revisions.json` are replaced, and the old
pins are kept on those two entries under `superseded` for audit. To reverse before the ADR-454
run: supersede this ADR. After the run it cannot be reversed.
