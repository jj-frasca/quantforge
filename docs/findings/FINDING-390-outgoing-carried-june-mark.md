# FINDING-390: Outgoing holding at an unobserved June mark

Date: 2026-12-18. Source: `44919952e5fcf8935bdc23f8cf2eeb793d6998a1`.
Status: **Synthetic closing-mark conformance mismatch; actual incidence unmeasured.**
ADR-480 remains proposed, unfrozen and unrun. No scientific adoption or runtime
repair is made here. The exposed reviewer abstains from the GP rule and its
same-rule successors.

ADR-480 §2.5(c) requires `NOT_RUN_INPUT` when an ongoing class is held without
its closing June mark. Section 2.6 says a gap ending after the holding year's
June is not an inside-year gap: §2.5 decides. The proposed monthly adapter instead
carries that June flat, and the unchanged account can liquidate the OLD lot at
that unobserved value. Excluding a missing-June class from the NEW formation
under §2.4 does not protect the outgoing holding.

## Fixed comparison

The [protocol](../evidence/FINDING-390/protocol.md) and independent
[pre-review](../evidence/FINDING-390/pre-review.md) preceded execution. Two invented
configurations use pre-fixed schedules without any fundamentals or ranking:
20 equal holdings at June 2012; remove X and retain 19 flat holdings at June
2013. X is flat through May. In the missing-June case its ordinary May–July step
is +20%, with June absent; the control explicitly observes +20% in June and
zero in July. Both then have a flat August mark. There is no ending or terminal
event. The control's intermediate observation is an assignment, never an
estimate of the missing world's unknowable June price.

Both cases charge 10bp per unit of one-way turnover, including entry and the
June rebalance. The missing world's one carried June is 1/240 = 0.4167% of
old-year held member-months, below the unchanged 2% cap.

| Invented case | Closing-June refusal | June net return | July net return |
|---|---|---:|---:|
| Missing June | Required, but absent | −0.0001000000 | 0 |
| Observed June control | Not required | +0.0098811881 | 0 |

The control oracle is `0.01 − 0.001 × (2 × 0.06 / 1.01)`. In the missing case,
X's total-return index remains 1 in June, then rises to 1.2 in July after the
account has sold it. Its step is not earned by the old holder or by a new one.
This illustrates why a carry exposure cap cannot validate an unobserved
liquidation value. It does not identify the actual return allocation within a
missing interval, the direction of any real-data bias, or an affected real lot.

## Mechanism and scope

`total_return_panel` writes a flat value for each interior gap month.
`annual_buy_and_hold_returns` sees an ordinary numeric June price, calculates
returns for the old weights, and rebalances into the new target. It does not
know which observations were carried. Its existing missing-price refusal is
never reached. `carried_shares` reports the exposure fraction but cannot restore
a closing mark. The shared ADR-454 account is behaving according to its supplied
panel; the mismatch concerns the proposed ADR-480 adapter/account composition.

The existing assembly regression checks that a carried June cannot be bought.
This witness instead fixes the old holding and removes it from the new target,
so it tests a different boundary. No new target-selection policy is proposed.
`evaluate_adr480` catches `ValueError` from its account path and maps it to
`NOT_RUN_INPUT`, but an absent refusal cannot reach that catch. This is source
review of the mapping, **not an executed full-evaluator verdict**. The witness
runs only adapter, account and carry counters; no formation, size calibration,
primary test, launcher, one-shot root or real input is invoked.

FINDING-389 retains its own historical June-fallback evidence. Later owner
913e8ba89 changed that fallback convention; this check concerns an ordinary
ongoing gap, with no fallback event, and does not repeat the fallback study.

## Reproduction and disposition

Run with project Python from repository root:

```sh
backend/.venv/bin/python docs/evidence/FINDING-390/replay_pinned.py
backend/.venv/bin/python docs/evidence/FINDING-390/replay_pinned.py --require-conformance
```

The first replays only named Git source/protocol/package files from the reviewed
revision in temporary scratch and emits the retained [receipt](../evidence/FINDING-390/receipt.json).
The second deliberately exits 1 with `outgoing lot liquidated at unobserved June mark`;
the [red assertion](../evidence/FINDING-390/intended-red.txt) is retained evidence,
not a skipped or weakened CI test. Normal replay asserts the observed-June
oracle and verifies the retained missing-case behavior. The 1e-14 comparison
is software rounding tolerance only. Independent reproduction and scope review
are retained in [independent-review.md](../evidence/FINDING-390/independent-review.md).

No real-data prevalence census is performed. Before freezing ADR-480, its eligible
owner and outside reviewer must resolve the outgoing closing-mark requirement
and test the complete composition; this finding does not authorize an invented
June exit, source substitution or relaxation of the rule. Shared ADR-454 semantics,
all frozen cohorts/timing roots, and generated records remain untouched.

## Alpha implication and next experiment

The alpha case **did not improve**. All five scorecard Git objects equal the
FINDING-388 baseline: reuse its 3,335 retained research experiments, 607 symbols,
9,610,642 represented cumulative evaluations, 44 distinct graduate configurations,
and zero ADR-018 survivors. Paper maturity remains dated; unchanged evidence was
not rerendered. Latest ordinary discovery 50082276039 is already covered by F388.

Two constructed configurations, zero economic trials, zero selected rules and
zero untouched market/OOS windows were added. This improves evidence about a
prerequisite for honest economics; it is not successful negative economic research.
Next: a synthetic full-composition regression under the existing closing-mark
contract, followed by eligible independent review before any ADR-480 freeze.
For this exposed role, actual same-rule execution stays forbidden. The next dated
registered economic evaluation remains original ADR-418 on 2027-02-11 UTC under
its existing owner, immutable preflight and original geometry, with FINDING-370's
power qualification. No early observation or replacement is authorized.
