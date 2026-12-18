# FINDING-389: synthetic June fallback review protocol

Recorded before executing the witness, 2026-12-18, Codex W51 session 18.
Review target: `3ab8f9dcaed720afd67c6c4f66bae0e50c09ade1`.

## Question and comparison

Does ADR-480's monthly adapter, consumed by the unchanged annual account, implement
draft implementation choice 4's June last-mark fallback ("sold there, with no
return in the following month")? Compare a June fallback with a non-June fallback
and a complete, non-ending control. Check the calendar location of forced-sale
costs and reinvestment, and the held-month denominator.

All names and returns are invented. No real input, GP signal, ranking, portfolio,
calibration, source retrieval, or study outcome may be read or computed. This is
an integrity-only review of proposed software, not a new economic experiment or
adoption of ADR-480. The exposed Codex role continues to abstain from ADR-454 and
does not select a successor GP policy. Independent research review approved this
scope before the witness.

## Fixed witnesses and costs

Use May–August 2012 month-end labels. Invented class A has a zero-return May–June
step and an unpriced June–July ending. Complete class B has zero returns, except
for an optional +10% July return to expose reinvestment timing. Form the invented
equal-weight two-name account at May; repeat at June to inspect a boundary entry.
Charge c=0.001 per unit of one-way turnover; also use zero cost to isolate gross
timing. Non-June control: A's last mark is July, with an unpriced August ending.
No parameters will be selected from the results.

For the held-month denominator alone, replace B's complete June–August path with
one zero-return June–August gap. Its one carried July over two held months is
1/2 if A was sold in June; an extra A holding month would make it 1/3. This is a
fourth constructed configuration, still with no economic trial or selection.

Acceptance: every fallback's liquidation/reinvestment cost belongs to its last
mark month, and it contributes no held member-month after that sale. A monthly
shift, or a denominator month after liquidation, is a contract mismatch. Retain
actual results even if this hypothesis is false. Stop at the first bounded
review result; do not enlarge into economic testing or silently change either
ADR-454's shared account or the proposed study policy.

## Accounting and untouched evidence

Four constructed configurations (June fallback, July fallback, complete control,
and the denominator-only gap),
with May/June formation boundary checks and fixed 0/10bp costs. These are software
witnesses, zero economic trials, zero selected strategies and no new OOS window.
ADR-480's proposed 180-month geometry is not exercised. All frozen cohorts,
source captures and ADR-418's absent final-evaluation root remain untouched.

The current five scorecard Git objects equal the F388 checkpoint at 71609a598:
3,335 research experiments / 607 symbols / 9,610,642 represented cumulative
evaluations / 44 distinct graduate configurations / zero ADR-018 survivors.
Those are reused receipts, not recomputed outcomes; paper maturity remains dated.
The demonstrated research obstacle remains complete permissible PIT input and
account semantics. A synthetic defect can block honest evaluation, but cannot
improve the alpha case.
