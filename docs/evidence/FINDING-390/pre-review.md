# W51 session 19 independent research pre-review

Decision: APPROVE SCOPED SYNTHETIC CONFORMANCE REVIEW ONLY. This is not approval of ADR-480,
its freeze, its scientific adoption, or any real-input execution. The parent remains exposed and
permanently abstains from authoring/adopting the GP rule and same-rule successors.

Reviewed before any new witness execution: research-expert role; cold backtesting signal/account
contract and validation-methodology Author blindness; ADR-454 account, test, blindness and input
requirements; ADR-479; ADR-480; current adapter, assembly, runner, unchanged annual account and
existing carried-June assembly test. No data tables, actual FSDS/price/return payloads, GP/ranks,
sealed material, provider or one-shot root was opened or executed by this reviewer.

Source review pin: HEAD 44919952e5fcf8935bdc23f8cf2eeb793d6998a1.
Git blobs: adr480_inputs e102b70535aed740a1c499305b3b776755db89c5;
adr480_assembly 723bb780943666f67a882dacae0615bb059749f6;
preregistered_account d666c42f6dae39826ffb9762ff3baeb0cbcbb03f.

## New question and economic mechanism

Outgoing holdings need an honest valuation at the annual June close as much as incoming holdings
do. Dot's reviewed carried-June rule and the current assembly regression prevent buying a new lot
at an unobserved June price. That test does not exercise the outgoing prior-year lot: the adapter
fills the gap flat through June, and the account may then rebalance away from that old lot using
the carried value. The later cumulative step can consequently belong to nobody in the account.
This is distinct from the already reviewed fallback June/July delay and paired-world target
invariance. No actual affected held security or result is established by source inspection.

ADR-480 section 2.6 states that a gap whose by month is after the holding year's June is not an
inside-year gap and section 2.5 decides. Section 2.5(c) requires NOT_RUN_INPUT for a held class that
kept trading and lacks its closing June mark. The under-2% carry cap must not license an invented
terminal June value. The precise handling of ongoing classes must remain for the eligible owner
and outside scientific review; this role must not invent an exit rule or source substitution.

## Allowed bounded witness, to be recorded before execution

1. Use a fully invented monthly class panel and pre-fixed holdings. No fundamental formation or
   ranking code, real issuer, real table, acquisition/pending set, GP hypothesis or active test.
2. Hold invented X in the old year; omit its June mark inside a multi-month ordinary gap and
   remove X from the next June's declared target. Keep all other classes observed and flat.
   Use enough named invented holdings to keep the known carried-month ratio below 2%, separating
   the closing-mark requirement from the carry cap. No witness search or tuning after results.
3. Compare to one otherwise identical observed-June control. Fix the chosen synthetic gap return,
   months, schedules, costs and expected June refusal/observed control behavior before execution.
   Preserve every attempted configuration; disclose fixed assignments as toy fixtures, not
   evaluated economic configurations or an untouched market/OOS window.
4. Charge c=0.001 per one-way turnover under unchanged account arithmetic. State the expected
   missing-mark refusal from the written contract. A failure is a construction mismatch, not a
   preferred numerical return, alpha test, lower-bound estimate or successful negative research.
5. Exercise only adapter->account and carried-share boundary, with fixed schedules (or stubbed
   formation without any GP); no evaluate_adr480 size calibration, launcher/run_once, data roots,
   actual source reads or resumed study. Pin source hashes and retain exact script/output.
6. If mismatch is observed, write one finding with source-pinned reproduction and independent
   result review. Do not patch shared frozen ADR-454 account, adopt a new ADR480 convention,
   alter thresholds/data, freeze pins, or duplicate Dot's ADR479/receipt review. Any owner fix
   must preserve the original witness and undergo its own governance.

## Acceptance and limits

PASS for this check means the missing closing-June old holding refuses before an account return
is accepted, while the pre-fixed fully observed control computes with costs. A computed carried-
June liquidation is FAIL against the stated closing-mark contract. This review establishes only
that this new check is economically motivated and permissible, not its result. If the owner
already has an exact outgoing-lot cross-June receipt, stop and reuse it instead of repeating.

The alpha case cannot improve from a constructed witness. This can improve the ability to
honestly evaluate the proposed monthly input route. Actual GP execution remains forbidden here;
ADR480 remains unfrozen and requires outstanding source/construction and eligible-author reviews.

Clarification before witness execution: testing `adr480_runner._leg` may assert a raw ValueError
under the closing-mark contract; the top-level NOT_RUN_INPUT mapping is source-reviewed only
(the evaluator catches ValueError from _leg). Do not execute the full evaluator/calibration or
claim that this synthetic check observed a top-level verdict. If _leg instead computes, the
finding is that this adapter/account boundary lacks the required refusal, so an absent exception
cannot be converted by that catch. Fixed schedules remove X from the next target consistently
with the assembly no-admitted-June policy. This does not establish actual study affectedness or
full real-input admission. The parent's dormant bank-sentinel source observation is NOT approved
as an additional witness or study in this unit.
