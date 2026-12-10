# Bounded independent review — CI portability repair

**APPROVE the narrow repair.** This is a CI/test-construction change, not a source-policy, financial-method, threshold or actual-study change. The ongoing foreground full gate and exact post-push CI still must succeed before the repair is declared green.

Reviewed focused diff: two paths,9insertions/1deletion. No implementation, repository evidence, registered root, source or provider was changed by this reviewer. This report is the only new file written, in /tmp. No actual source, scorer, account or peer454 input/outcome was replayed or qualified; permanent454 abstention/quarantine remains binding.

## Witness availability in shallow CI

The exact failed CI log identifies a missing original12073aeb83a3dddffc0011f4abc295b62576ffaa tree in the default shallow checkout. The workflow adds only `git fetch --no-tags --depth=1 origin 12073aeb83a3dddffc0011f4abc295b62576ffaa` in the backend job after checkout and before dependencies/lint/tests. It neither fetches full history nor changes the frozen object/hash requirement. The existing contents:read permission and test/coverage commands remain unchanged. This makes the required immutable witness available, rather than weakening or skipping its verification.

The retained local bare shallow proof records the original lookup exit128, bounded-fetch exit0 and recovered input SHA256ddc471b1763672114bed025629cca973f0565a7799d5d044e55d3f37af287fd2. That is the same witness hash already pinned in the frozen protection source metadata. I did not open that pool or redo source qualification. This proves the bounded Git-object remedy locally; GitHub's actual fetch/run still requires CI confirmation.

## Timezone fixture portability

The exact failed CI log identifies missing system zoneinfo US/Eastern. The fixture now passes an explicit `pytz.timezone("US/Eastern")` object to the same tz_convert call. pytz is already present in the unchanged lockfile (2026.2, via existing dependency); no package installation or dependency update was introduced. This avoids requiring an optional OS backward alias while still exercising the same US/Eastern-native domain. The original assertion `[5,4,5]` UTC hours, canonicalization code and timezone-domain refusal tests are unchanged.

Retained canonical-only PYTHONTZPATH reproduction is an actual1FAIL before the patch; focused after-patch result is2PASS1.94s. The failed master run independently shows exactly these two failures with18858passes. No skip, xfail, relaxed assertion, alternative input, source request or economic rerun appears in the diff.

## Frozen-study and publication boundary

Only the CI workflow and one current test-fixture construction changed. Original pre-target source/test snapshots and reviewed327c manifest remain historical evidence, not rewritten to pretend the new current test bytes preceded source exposure. In particular this new fixture version does not acquire pre-target reusable-hash status for454; the original exact-hash-only reuse/knowledge quarantine still applies. Original production binder/vendor/kernel/driver/preflight/scorers/accounts and the absorbing actual attempt remain unchanged. The repair grants no source retry, new root/window or study replay.

The inspected foreground log was still progressing at about40percent backend tests, without a terminal exit result. I have not claimed full-gate or CI success. Complete the current full foreground gate, normal safe publication and exact CI/watch verification; if the GitHub fetch or Linux test remains red, fix the CI cause without reviving the study or weakening verification.
