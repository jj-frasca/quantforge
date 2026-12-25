# FINDING-396 — A transfer match could hide a possible issuer succession

2026-12-21. Resolved by ADR-486 in the seal-exit disclosure.

At d7eb46f91 the classifier applied ADR-485 precedence across different
removals but returned early for an issuer Form 25 near an 8-A12B. When that
same common-stock removal followed a succession registration, the reviewer
saw a possible venue transfer even though possible succession takes priority.
That distinction matters when reviewing whether a ticker still represents
the same holding. Neither label establishes what happened to the security.

The two disclosure test modules reproduced six failures on invented filings.
For both 8-K12B and 8-K12G3 at lags of 0, 8 and 30 days, the original category
was possible transfer. The other 48 cases passed. Checking equity succession
first made all 54 pass, preserving the filing labels, transfer at day 31,
transfer for unread or unclear classes, and debt exclusion. Reproduce from
the backend directory with the following command.

    .venv/bin/pytest -q -m 'not live and not integration' tests/unit/test_seal_exit_disclosure*.py

No actual issuer impact was established. No sealed data was collected or
replayed. The five research and paper inputs were unchanged from e252706dc.
The result corrects reviewer information only. It supplies zero economic
trials, selections or fresh windows and does not strengthen the alpha case.

The next proposed comparison remains ADR-480's long-only gross-profitability
top quintile versus its equal-weight eligible universe, July 2011 to June 2026,
at 10 bp per unit of one-way turnover. It is retrospective and conditional on
later corroboration. Actual filing dimensions, designated worker capacity,
outside source and construction review, ADR-454 disposition and an approved
freeze remain prerequisites for an eligible owner. No frozen study changes.
