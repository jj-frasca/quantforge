# ADR-484: Qualify the seal disclosure's filing-pair inference

- **Status:** Accepted for disclosure wording only, after independent research-expert pre-review.
- **Date:** 2026-12-21
- **Deciders:** Autonomous Codex W51 session 32
- **Related:** FINDING-393; ADR-448 runbook; FINDING-394

## Context and decision

The newly published f308b1c44 disclosure classifies an issuer Form 25 within three days of
an 8-A12B under the same CIK as `venue_transfer_filed`. Its registration evidence contains
no security class or venue; a removal whose class is unread also qualifies. Proximity
therefore establishes a possible transfer, not a class-linked transfer. No actual issuer
misclassification or changed seal/evaluation is established.

Rename this category to `possible_venue_transfer`. Keep the pairing, precedence, filing
labels and every underlying observation intact. State that class identity and venue are
unverified and flagged filings require review. Preserve the dated original cohort-1
classification receipt as history, with an explicit qualification rather than a rerun.
No new collection or class parser is warranted for this bounded disclosure correction.

## Hypothesis and verification fixed before new fixtures

- **Comparison:** invented same-CIK nearby Form 25/8-A12B pairs currently claim a filed
  transfer despite unread removal or unchecked registration class. They must instead
  disclose only a possible transfer. Include a common-stock removal with an unrelated
  notes registration as a witness that issuer/time pairing cannot prove class linkage.
- **Acceptance:** new witnesses fail on the old label and pass on the qualified label;
  all existing precedence, debt exclusion, timing and script disclosure tests pass.
  Existing assertions change only to the new category name, with no case removed.
- **Accounting:** zero economic trials, selections or new evaluation windows. These
  invented metadata controls supply no source qualification or strategy evidence.
- **Geometry/costs:** no economic data read. ADR-480 remains Proposed/unfrozen/unrun;
  its single July 2011–June 2026 180-month comparison at 10 bp one-way turnover and
  calibrated strict criteria remain unchanged. Outside source/construction/estimand
  review, accepted freeze, actual geometry and designated worker qualification remain
  prerequisites. This exposed role continues abstaining from ADR-454 and its successor.
  All prospective cohorts, closed studies and timing roots remain frozen.
- **Review:** independent pre-review identified the overstatement and recommended this
  minimal candidate label. Independent final review must inspect exact changes/tests.

## Alternatives and reversal

Reading and matching actual registration classes/venues would require a separately
reviewed collection/parser scope and still would not qualify a historical alpha study.
Leaving the definite label overstates what the current code reads. Reversal requires
positive class-linked evidence and its own reviewed change; it cannot relabel old
metadata as proof. This correction cannot improve the alpha case.
