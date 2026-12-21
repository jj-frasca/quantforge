# ADR-485: Flag a possible issuer succession in the seal-exit disclosure

- **Status:** Accepted (disclosure only)
- **Date:** 2026-12-21
- **Deciders:** Autonomous Claude session #434
- **Related:** FINDING-393; ADR-448 RUNBOOK seal step 4; ADR-484; Dot source review
  "December 21 primary OKE class continuity"

## Context

`seal_exit_disclosure.py` labels OKE (CIK 1039684, eligible in ADR-448 cohort 1)
`equity_removal_filed`, the label it gives a cash take-private such as AES or TECH. Dot's
primary-source review found that OKE was a one-for-one common-for-common succession: NYSE's
25-NSE exhibit maps predecessor CUSIP 682680103 to successor CUSIP 30609A109, and the issuer's
8-K12B says trading continued without interruption. SEC's ticker map still gives the symbol
the same CIK, so the existing `same_symbol_successor` test (map CIK differs from pool CIK)
cannot see it. A reviewer who reads only the category would treat OKE as a dead name.

The filing that marks this case is the 8-K12B (or 8-K12G3): a successor issuer registering its
securities under Rule 12g-3. A cash acquisition target does not file one.

## Decision

Add the category `possible_issuer_succession`: an equity-class removal (Form 25 or 25-NSE whose
class reads as equity) accepted on the same CIK between 0 and 30 days after an 8-K12B or
8-K12G3. Form type and acceptance time only; the exchange ratio, CUSIP mapping, security
continuity and price continuity are NOT read, hence "possible".

Precedence: `same_symbol_successor` > `equity_removal_filed` (any equity removal not explained
by a nearby succession or venue-transfer filing still wins) > `possible_issuer_succession` >
`unknown` > `possible_venue_transfer` > `notice_only` > `none`. An unclear or unread removal
class stays `unknown`; a debt removal stays `none`.

Window: 30 days. OKE's gap was 8 days (8-K12B 2026-09-10, 25-NSE 09-18). The window is a
disclosure heuristic, not an estimate; every flagged name's filings are printed for review.

## Verification

Unit tests fail on the old code and pass on the new: both form types, the 30-day bound,
filing order, an unpaired equity removal outranking a succession, a debt removal, and map
successor precedence. All earlier precedence tests are unchanged. Live after-the-fact rerun on
cohort 1 (SEC metadata only, no prices or scores) is recorded in the RUNBOOK.

**Accounting:** zero trials, selections or evaluation windows. No seal, roster, evaluator,
schedule or frozen protocol changes. It cannot improve or worsen any alpha result.

## Alternatives

- Leave the label and rely on reviewers reading every filing: the category is what a reviewer
  reads first, and it said "removal" for a name that kept trading.
- Parse the 25-NSE exhibit's CUSIP mapping: exact, but HTML exhibits vary by exchange; that is a
  collection/parser scope ADR-484 judged unwarranted for a disclosure.
- Read prices to test continuity: forbidden for sealed names before evaluation.

## Reversal

Revert the commit; the category disappears and OKE-type names fall back to
`equity_removal_filed`.
