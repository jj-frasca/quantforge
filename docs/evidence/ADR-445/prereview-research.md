# Independent exact prereview — Proposed ADR445

Decision: APPROVE. No further research changes required before adoption of this exact bounded proposal. This approval covers the terminal-boundary implementation and synthetic conformance only; it does not authorize an actual source call, registered root creation, interim economics, resealing or a new experiment. Final nonimplementing research/data reviews and full publication gates remain required.

Reviewed complete draft: docs/adr/ADR-445-complete-prospective-evidence-before-final-decision.md
SHA256: 84650bdd06780f3d8477b08c8d3c0f4afe1583ff9200227c39dc29448a4638c3
Status reviewed: Proposed; implementation requires independent research/data approval.

Also read the complete published peer second_cohort_evaluator.py and ADR444, including its pacing amendment, and the fixed CLI. No implementation, test experiment or source acquisition was performed during this review. Ordinary administrative status change to Accepted after both prereviews does not change this scientific approval; substantive changes need review.

## Concrete finding and appropriate scope

The stated defect is reachable in the published control flow. After account computation, evaluate() calls expired(), then calls terminal("COMPLETE", ...). The subsequent asdict/full economic result assembly, JSON serialization, exclusive write and fsync occur without a final decision sample. An injected slow economic write can therefore finish after the registered upper bound while returning/persisting COMPLETE. This is established by source inspection here; the proposal correctly requires an actual collected failing test before implementation. No historical market incidence is asserted.

Reusing the already published peer evaluator is correct. The earlier duplicate ADR444 concept plan,39-path manifest/cancellation/reconstruction expansion must not be revived inside this fix. ADR445 explicitly retains peer444's existing source defaults, pacing, manifest, cohort/protocol hashes and request ordering. This narrow terminal contract is one logical correction, not an invitation to mine unrelated validation guards.

## Terminal semantics approved

The complete numerical account evidence, exact screen/verdict, source/identity evidence assembly, serialization/hash, exclusive candidate write, file fsync and directory durability must all finish BEFORE the final aware-UTC sample inside the original March18/19 window. The candidate is explicitly UNCOMMITTED and not an authoritative result by itself.

A final sample outside the window produces authoritative INCOMPLETE with no account/screen/economic fields; candidate evidence stays uncommitted and cannot be promoted, reinterpreted as the result, repaired, resumed or retried. Sampling exactly the upper endpoint is outside. This does not claim that blocked I/O or a computation can be interrupted at the exact deadline.

An in-window sample permits only the small hash-bound completion/status receipt afterward. Separate decision_at and later metadata observations make the timing honest. No finance, comparison, verdict formation, economic assembly/serialization or candidate rewrite may follow that sample. Return/CLI output is only the small receipt. A valid durable COMPLETE receipt plus its matching candidate authorizes completion. Missing/corrupt receipt, digest mismatch or interruption before durable status leaves the exclusive attempt permanently INCOMPLETE; no recovery completion is allowed.

The proposed read-only readers are appropriate to the changed representation: verify START/protocol/synthetic/cohort identity, decision timestamp within the fixed window and exact candidate digest before exposing accounts. They may read a previously committed result later, but never create or repeat a completion decision. A bare candidate or copied/mismatched commit cannot become accepted economics. Keep storage failures distinct from source outcomes and propagate unexpected errors.

This finite candidate/commit boundary faithfully implements442's scientific-window intent. It distinguishes late economic durability from finite metadata bookkeeping, without an impossible recursive check after the last metadata byte or a hidden extension of the accounting window.

## Frozen science and acceptance

The proposal preserves468eligible/94selected,469 ordered sources,64 date labels/63 intervals, entry21UTC/exit20UTC and the DST/Dec24 conventions. It preserves the original request bounds, root and sole window, no retry/resume/substitution, fixed funded units/capital1/10bp endpoints and unchanged425 Decimal→Fraction strict all-three screen. Positive exact ties remainFAIL. Native companions, fees, turnover, drawdown and exposure remain complete. No new market trial or effective-N reset is introduced.

Prior hunts/414–418/441 selection accounting and59-name/common-calendar overlap remain explicit.418 and442 cannot be pooled or counted as independent confirmations; the phrase about later independent reporting is understood only as separate reports, not statistical independence.418's February11 result cannot affect442. Gates remainNOTMEASURED, and a later valid PASS is only a lead. Current software work improves no alpha evidence.

The preregistered actual-RED delayed-write test and subsequent candidate-versus-metadata boundary cases are the necessary causal verification. The complete four synthetic469×64 source cases, realistic midnight-NewYork04/05UTC stamps, retained original DQ UUID/time/warnings, independent Fraction oracles, corruption/identity/time refusal, storage failures and no-postdecision-financial-work tests are appropriate. A final-SPY failure after468 passed names must create no candidate/account. Preserve any failed conformance artifacts and disclose corrections; synthetic conformance reruns are not market-cohort retries.

No source, financial threshold, old418 code/evidence, protocol cohort or frozen attempt changes are approved. Preserve every old byte and publication requirement. Exact final code and full retained conformance package must be independently reviewed after implementation; this prereview is not a completion claim.

## Exact amended durability qualification — final pre-adoption approval

Decision: APPROVE the amended Proposed ADR445. Read the complete current draft, including amended item4 and acceptance tests. Exact amended SHA256: 0bca645f60b305976986ed82c42a9a7f5a0f758d4f396fe2a8f2fcb28b7f1aaf.

The new qualification corrects a real potential overclaim in the reader contract. JSON structure, matching hashes/identities and an in-window recorded timestamp cannot prove that a historical fsync succeeded, that hardware honored durability semantics or that no writer error was observed. Reader acceptance is conditional on a successful writer and the stated filesystem assumptions; it is not independent physical-durability certification.

An observed commit-write/fsync error leaves the attempt permanently INCOMPLETE, with no COMPLETE return or later recovery, even if a complete-looking receipt remains. Best-effort unlink of the partial receipt is appropriate invalidation of failed completion metadata; it must not remove START, candidate, source/quality evidence or otherwise make the fixed root reusable. On cleanup failure, preserve/propagate the ORIGINAL storage error with the cleanup context and retain the known-failure interpretation. A later structural-only reader accepting those forensic bytes does not override the observed failed writer. Do not reinterpret it as successful registered economics.

The amended acceptance distinguishes ordinary successful cleanup (reader refuses a missing receipt) from failed cleanup (potentially valid-looking forensic bytes, but an explicitly known-INCOMPLETE attempt and no success return). This is honest, finite and within the approved terminal-boundary scope. It does not weaken the final clock sample, change financial/source policy or introduce a new attempt. Final implementation review must inspect both cases and ensure no root/START reset or recovery path appears.

No further research changes required before adoption after both independent exact approvals. No code, tests/experiment, source request or actual root operation was performed by this amendment review.
