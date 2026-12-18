# FINDING-389: June fallback timing in the proposed monthly account

Date: 2026-12-18. Review target: `3ab8f9dcaed720afd67c6c4f66bae0e50c09ade1`.
Status: **OPEN, synthetic conformance defect; pre-freeze blocker**.

ADR-480 is proposed, unfrozen and unrun. Its monthly adapter does not implement
draft implementation choice 4's June fallback: "sold there, with no return in the
following month." Liquidation, reinvestment and costs occur in July instead.
No GP result, real-input incidence or alpha effect has been measured.

## Fixed comparison and result

The [protocol](../evidence/FINDING-389/protocol.md) fixes invented inputs, controls,
costs and acceptance before the parent witness executes. Independent research
review approved integrity-only scope. No market data, fundamentals, ranks or
study account were opened; this is not authorization for an exposed role to
author or adopt the same GP rule under a successor number.

Two invented names start equally weighted in May 2012. A has flat marks through
June and an unpriced July ending; B gains 10% in July. Cost is 10bp per unit of
one-way turnover. The standalone oracle sells A's half and buys B's half at the
June mark, costing 10bp of account wealth; B then supplies the whole July return.

| Synthetic monthly net return | June | July |
|---|---:|---:|
| Draft June-sale contract | −0.001 | 0.100000 |
| Actual adapter → unchanged account | 0.000 | 0.049047619 |

The July difference includes changed gross exposure, not merely shifted costs.
At zero cost the actual July return is 5%, versus 10% after the stated June sale.
The flat non-June fallback control sells in its actual July last-mark month;
the complete flat control incurs only the initial entry cost. Thus the defect
is specifically demonstrated at the protected June mark.

The already registered June-entry boundary check also executes: forming both
names in June charges the initial 10bp there and still returns 0.049047619 in
July. It does not cure the delayed fallback. No alternative formation policy
is selected from this check.

A separate denominator-only witness forms at June: A's fallback is in June and
B spans June–August with one carried July. `carried_shares` reports 1/3, counting
an extra A event month after its stated sale, instead of B's one carried month
over two held months (1/2). These large synthetic fractions illustrate the
denominator defect; they do not establish that a real leg crosses the unchanged
2% cap. No threshold is altered.

## Mechanism and scope

`total_return_panel` removes a non-June fallback's final mark and uses the preceding
month as `TerminalEvent.last_close`, with the removed step's return. This makes
the account consume the fallback at the last-mark month. For June it deliberately
keeps the mark, because it may be a formation price, and sets `last_close` to June.
`annual_buy_and_hold_returns` consumes an event only at the **next missing price**,
when its `last_close` equals the previous row. Hence a June event executes in July.
`carried_shares` similarly includes an event whose last close equals formation.

The account behaves according to its existing interface; this finding does not
change that shared ADR-454 interface or any frozen protocol. The proposed adapter
and its reuse claim fail to express their own June-sale contract. The owner must
resolve that mismatch before freezing ADR-480, through reviewed ADR-480-only
semantics or explicit refusal. Moving the contract into July merely to fit this
implementation is not an independently justified correction.

Actual-data prevalence is deliberately unmeasured. The complete wrapper, input
pins, ADR-479 outside review and known June price gaps remain separate unfinished
requirements. This review neither qualifies them nor duplicates their acquisition.

## Reproduction and verification

From repository root:

```sh
backend/.venv/bin/python docs/evidence/FINDING-389/replay_pinned.py
backend/.venv/bin/python docs/evidence/FINDING-389/replay_pinned.py --require-conformance
```

The first checks and emits the retained [receipt](../evidence/FINDING-389/receipt.json);
the second deliberately exits 1 at `June fallback violates draft sale-month contract`.
That is a retained red conformance witness, not a skipped or weakened CI test.
No production fix is claimed. Four constructed configurations, zero economic
trials, zero new selections and no untouched OOS window. All 14 inherited adapter
tests pass, demonstrating that the current suite misses this composition boundary.
An initial witness equality assertion encountered ordinary binary rounding at
5%; the final witness uses 1e-14 for software comparison only. No market outcome
or scientific threshold was involved. Independent reproduction used a separately
constructed 100% July move and found the same mechanism; its different inputs
and result are retained in the [review](../evidence/FINDING-389/independent-review.md).

The replay copies only the nine named code/protocol/package files from the
reviewed Git revision into an isolated temporary directory, then runs the
unchanged witness with project Python. It reads no actual input. This preserves
the exact receipt after later source edits. Direct `witness.py` invocation uses
current source and may emit different source hashes or fail after a correction;
never overwrite the original receipt to match a later implementation.

## Implication and next experiment

The alpha case **has not improved**. The unchanged scorecard remains zero ADR-018
survivors; this is useful account-capability evidence, not negative economics
for GP. The next useful authorized unit is an independently reviewed synthetic
June-sale/refusal correction by the existing ADR-480 owner, followed by full
input/account qualification before an eligible author freezes any study.
The next already registered economic evaluation remains ADR-418's sole
February 11, 2027 UTC window under its original owner and immutable preflight:
64 closes / 63 intervals, funded fixed units, 10bp each side, EW/SPY/cash controls,
strict positive net excess over all three, with the existing power qualification.
No early probe, changed evaluator, interim price look or alternative cohort is
authorized by this finding.
