# Independent research review — merged ADR431 software conformance

Decision: APPROVE merged-source constructed conformance. Parent foreground fullgate/publication CI are separate required gates and were not run by this reviewer. No actual source acquisition, real study replay, frozen-root access, protocol adoption or economic market experiment occurred.

Base/recovery: owned recovery f525a9c30 rebased to f5c76da91 on origin a156e6613. Read actual merged ADR430/432/433, their implementation diffs and new shares_scale module. Parent retained a new software-only conformance execution at /tmp/qf-w50-s3-431-postrebase. Prior constructed artifacts and executed hashes remain unchanged.

Independent result verification:
- Ran the previously retained stdlib-only independent artifact checker against postrebase retained JSON/XML (no app/evaluator imports and no acquisitions). CLOSED0/PASS; log /tmp/qf-w50-s3-postrebase-independent-research-check.log. All2520original financial rows, disclosure eligibility/preceding-cutoff, manual F-score/quality/DCF/value/combined scores, selection and Fraction/native account wealth checks pass. All source hashes listed by the new summary match current tree at review time. Calendar hour21 is preserved.
- Compared full parsed prior corrected result to full parsed postrebase result, deleting ONLY id and checked_at from the six actual quality_report objects in each. Complete equality PASS. No dropped fields, statistical tolerances or scalar-only subset comparison. Exact original input gzip bytes also match. Thus all score/citation/history/security/calendar/price/event/account/exact-screen/scientific output fields match for this one constructed fixture.
- Six reports have fresh actual DQ IDs/times as expected; no audit metadata was fabricated for byte equality. Runtime changes: Pydantic2.14.1→2.14.4; Python3.12.13/NumPy2.5.4/pandas3.0.6/lxml6.1.3 unchanged. DCF defaults, DQ defaults and complete recorded Decimal context remain exact.

Actual merged scientific policy effects:
1. Upstream ADR430 adds identity_gross exclusion to PE/PS histories/current ratios and suppresses DCF contribution when the latest year is gross. This is an upstream scoring-policy change; never claim this branch preserved pre-rebase scorers globally. The original-node evaluator reuses the merged existing scorer unchanged. Its >=2positivePE/PS rule consequently refuses histories losing needed components; no fallback/threshold change was added by recovery.
2. ADR432 adds optional shares_scale_repair metadata to AnnualFundamentals and a scale repair only in parse_company_facts_history. The original filing verifier constructs AnnualFundamentals directly from audited original nodes and NEVER invokes parse_company_facts_history or scale_repairs. Therefore no new repair/default numerical transformation is introduced into431 original-source facts. All retained original/priced histories preserve shares10 with no repair field in dumps.
3. ADR433 DOES reach431 through quality.piotroski_f_score→shares_scale.scale_suspect. It voids no-dilution on checkable scale-suspect original operands, without rescaling them. All fixture identity ratios equal1 and net income100/150 is below the classifier's$1M checkability floor, so no-dilution remains unchanged. This conformance fixture is not a test/certification of the new classifiers' gross/scale branches or actual filer incidence. Their independent upstream tests/fullgate remain relevant.
4. ADR434/435 sweep ticker/pool lifecycle changes do not enter this separate original-bundle evaluator. record.py adds retire_absent_issuers but no compute_fundamental_record behavior changes in the inspected rebase diff. No generated pool was changed by this work.

Supplemental consumed-code receipt:
The inherited run_constructed SOURCES list does not list the newly imported shares_scale.py. It inventories selected source files, not the complete import graph. Preserve the summary as actually executed; do not rewrite it to pretend a larger runner inventory existed. Current file read/hash and call-chain review supply this explicit supplemental receipt:
app/data/shares_scale.py SHA256 e07d5980df3f337dae0417147b0cc69319c3b57fff39f35e3478de7336389500 (full path backend/app/data/shares_scale.py). The module was present in merged parent a156e6613 before conformance, is called by merged quality as above, and exact current hash is recorded independently here. This limitation does not change numerical conformance or imply universal import-graph attestation.

Interpretation: constructed accounts still selectQFA thenQFE; gross0/exactnet−2/1001 for selected/EW/SPY, ties versus both risk controls and loss against cash. Both strict screensFAIL; all financial gatesNOTMEASURED; alphaNOTimproved. No frozen cohort, original418/root/window or expired422 changed. Future methodological use must identify merged scorer policy; source-hash differences must never be hidden behind equal fixture output.

The finding-number collision is documentary: peer now ownsF361; renaming this recovery findingF362 after its individual recovery publication can preserve all original executed artifacts/review labels and disclose historical references. No artifact rewrite or source rerun is warranted solely for a namespace change.

Postrebase artifact SHA256:
- input.json.gz: 504aca279bc1bd77a1024ccbea55500f476731ec87b8f6340d9677628c53b34b
- result.json.gz: ca10ca8b95a5f80d3932f74ce979734db12c9b770bb647fdfe639853679d6c02
- summary.json: 0cc7e8b7100e073910dc9f381e61f923f25b85a5581318648902f00ec79766cf
