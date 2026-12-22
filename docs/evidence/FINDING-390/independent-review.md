# Independent constructed-account review

Decision: APPROVE bounded conformance finding, not scientific adoption or an ADR-480 run.
Reviewer: session-19 research-expert child, independent of the witness author. The pre-review
was completed before the parent executed its witness. This review executed only the same two
pre-fixed invented configurations; no extra case, source payload, GP rank, calibration,
provider, study launcher, frozen cohort or timing root was used.

## Raw reproduction and source identity

Executed with the project Python:

```text
backend/.venv/bin/python docs/evidence/FINDING-390/replay_pinned.py
```

CLOSED 0. Output is byte-for-byte identical (`cmp`, CLOSED 0) to receipt.json. The replay exports
the reviewed Git revision 44919952e5fcf8935bdc23f8cf2eeb793d6998a1 into a temporary directory;
it does not substitute current source. Independently recovered all five source files from Git
and SHA-256 checked each against the receipt: all PASS. Independently reran the same replay with
`--require-conformance`: CLOSED 1 at the intended outgoing-lot assertion. This is the registered
contract failure, not a failing production test hidden from the gate.

The common fixture has 20 equal-weight old holdings, all observed through May 2013. The sole X
ordinary step spans May to July with a 20% move, so the adapter invents no subdivision of that
move: it carries June flat. The fixed next-June schedule excludes X, consistent with the new-
target no-admitted-June rule. Both cases have no terminal event or fallback. No June price is
recovered or estimated from the observed-June toy control.

## Independent exact arithmetic

Used Fraction arithmetic independently of the vectorized account:

- Missing June: X sells at carried index 1.0, with weight 1/20. The 19 remaining names each
  increase from 1/20 to 1/19. One-way turnover sum = 1/10. At c=1/1000, June net return =
  -1/10000 (binary output -9.99999999999999e-05). X's eventual July index is 1.2, but X is no
  longer held; July account return is zero.
- Observed-June control: X's invented 20% observed move contributes 1/100 gross account return.
  Its drifted weight is 6/101, while the others each weigh 5/101. The June sale and redistribution
  turn over 12/101. Net June return = 1/100 - (1/1000)(12/101) = 499/50500,
  or 0.00988118811881188 within 1e-14 of the account output.
- The missing-June old year has exactly one carried month among 20*12=240 held member-months:
  1/240 = 0.004166666666666667, strictly below the unchanged 2% limit. No terminal denominator
  or following-year fallback is involved.

These are two fixture configurations, zero market economic trials, and zero untouched market
windows. The difference between toy worlds is not an estimate or bound on the missing world's
true June return.

## Interpretation and required limits

ADR-480 section 2.6 says that a gap ending after the holding year's June is not an inside-year
gap and section 2.5 decides. Section 2.5(c) requires refusal for a still-trading held class
without a closing June mark. The current incoming-target exclusion does not prevent the outgoing
lot from being liquidated at its carried mark in this construction. The below-cap carried share
therefore does not establish honest closing valuation.

Source-reviewed `evaluate_adr480` catches ValueError from `_leg` and maps it to NOT_RUN_INPUT;
this witness never runs that full evaluator or observes its verdict. The adapter/account emits
no such exception, so the wrapper's catch cannot itself supply the missing refusal. Other
full-input or calibration gates might still refuse a real run. Actual prevalence, feasibility,
portfolio affectedness and GP economics remain unmeasured. Do not claim any actual study passed,
that all possible inputs are invalid, or that this witness improves the alpha case.

The review does not prescribe a new liquidation convention, repair the frozen ADR-454 account,
authorize ADR-480's freeze, or sign its outstanding source/construction review. An eligible owner
must resolve the closing-mark contract before adopting the proposed monthly study. Preserve this
source-pinned witness if later code changes.

Reviewed evidence identities (SHA-256):

```text
protocol.md d6bbaec73640ac85e6590888b552c63a1bb629d14598ada397289dd344bc8795
pre-review.md bb16a3ff7d03c1d0543cf64213cbfba2d95c0984ce4aef654b57db50a76276d9
witness.py 5d38132e1091671af75ba73f8230221a18a01d72d2236282dd77304536eda1bc
replay_pinned.py 921789122fdaaf304269abfc31c7866afcd94a7297a166f3036d03175398b05b
receipt.json 13b08043fbd345dd248a3556b35f94a6569f1ea0ac468fd127b9eec8ad457eae
intended-red.txt c88e8378ce199cb5298cecb70f84dfe1403df64e2c7fbd803c76e25b02ae0451
```
