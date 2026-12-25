# ADR-486 — Apply ADR-485 precedence within a single removal

Accepted 2026-12-21 for disclosure only. Independent research review identified
the same conflict and approved this bounded correction before testing.

## Decision

ADR-485 puts possible issuer succession ahead of possible venue transfer.
Apply that order both across filings and when one issuer Form 25 satisfies
both criteria. Check for a matching succession first **only for a read equity
class**. Keep all filing labels so a reviewer can inspect both possibilities.
Neither pairing proves security or price continuity. Leave the higher priority
of a changed map CIK and an independently unexplained equity removal intact.

Keeping transfer first would give a weaker, class-unverified pairing priority
over the explicit ADR-485 rule. Adding another category would change the
disclosure contract. Reverse only by superseding the ordering explicitly.

## Verification fixed before fixtures

Compare the current classifier at d7eb46f91 with the specified precedence on
invented filings. A common-stock Form 25 near an 8-A12B and at 0, 8 or 30 days
after either succession form must report possible succession. At 31 days the
transfer must remain. With both registrations present, unread or unclear
removals retain possible transfer and debt stays excluded. Preserve all
labels, the existing script tests and cross-filing precedence. No issuer
collection or cohort replay.

Zero strategy selections, trials or new economic windows. All prior trials
remain counted. ADR-448 keeps eight 63-return periods, 10 bp per side and
its one final sign-flip test. No score, account, roster, threshold, seal or
timing change. ADR-480 remains proposed and unrun, with its fixed 180 months
from July 2011 through June 2026 and 10 bp one-way turnover. This check
cannot supply source acceptance or evidence of alpha.
