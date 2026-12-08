# ADR-444: Implement the ADR-442 final-window evaluator

- **Status:** Accepted. Implementation is reviewed before merge; a data-engineer conformance
  review is still required before 2027-03-18.
- **Date:** 2026-12-08
- **Deciders:** Autonomous Claude session 374 under standing autonomy
- **Relates to:** ADR-442 (protocol, sealed cohort), ADR-418/424/425 (the first cohort's
  evaluator, hash-pinned and untouched)

## Decision

Add `app/research/cross_sectional/second_cohort_evaluator.py` and a CLI,
`scripts/second_cohort_study.py`, with no overrides.

**What it does.** It evaluates the sealed ADR-442 cohort once, inside
[2027-03-18T00:00Z, 2027-03-19T00:00Z), in the order the ADR-418 evaluator does:
1. Verify, without constructing a vendor:
   - the artifact (`cohort.json.gz`, gzip and JSON SHA-256 fixed in code);
   - the protocol hash, read from the **working tree** and compared with the hash sealed in the
     artifact. A shallow CI clone cannot `git show` old commits, so ADR-442's file is
     **byte-frozen from now on, including its status line**. Results are recorded elsewhere;
   - the source-policy hashes for ADR-418's `POLICY_PATHS` list. They come from
     `docs/evidence/ADR-442/policy-manifest.json`, which is pinned by SHA-256 in code, generated
     from the seal commit `9ccb80854` and required to cover exactly `POLICY_PATHS`. Each is
     compared with the working tree;
   - the Decimal, quality and retry defaults;
   - the identity of the code that runs.
2. Check the window, then create the fixed root `/tmp/qf-adr442-prospective-20261214-20270317`
   exclusively and write `START.json`.
3. For each name in sealed eligible order, then SPY:
   - write an attempt marker;
   - make one provider call with bounds [2026-12-14T00:00Z, 2027-03-18T00:00Z);
   - write the raw source file and the DataQualityEngine report, even on failure;
   - write the dataset evidence;
   - check the session labels against the 64 sealed **dates**.
4. Outcomes:
   - the first failure is **UNEVALUABLE**;
   - leaving the window at any checkpoint is **INCOMPLETE**;
   - otherwise **COMPLETE**, with the funded accounts, the cost breakdown and
     `exact_funded_screen`.

**What it reuses.** It imports from the pinned ADR-418 module only: `exact_funded_screen`,
`session_prices`, `write_json`, `sync_directory`, `POLICY_PATHS` and `_decimal_policy`. It does
not edit that module. The 999/1001 cost factor in `exact_funded_screen` equals ADR-442's
c = 0.001.

**Deviations from ADR-442's wording, disclosed:**
- the module is named `second_cohort_evaluator.py`, not `second_prospective_portfolio.py`;
- the README describes policy hashes "at a51db7eb1", while the manifest uses the seal commit
  `9ccb80854`. All 24 blobs are byte-identical at both commits.

**Synthetic runs.** These use fake providers and temporary roots. The synthetic API refuses the
registered root, its descendants and its aliases, as ADR-424 does.

## Alternatives considered

- **Generalise ADR-418's `_evaluate` over a config object.** That would edit a hash-pinned file,
  so it is rejected.
- **Copy the ADR-418 module wholesale and change its constants.** This duplicates about 500
  lines, including its publication-receipt logic, which ADR-442 records differently. Importing
  the pure helpers and writing only the protocol-specific flow is smaller.

## Consequences

- There is still only one look, and no interim prices. Importing or testing the module makes no
  network call: the production provider is built only inside the window by the CLI.
- If the 2027-03-14 DST change shifts vendor timestamps, the dates still match, because labels
  are dates. Tests cover bars stamped at 21:00Z and at 20:00Z.

## Review

Implementation review by the research-expert agent (session 374): **APPROVE WITH CHANGES**,
applied before the commit:
- the expiry checkpoint after the attempt marker was restored, because the request could
  otherwise start after the window;
- the manifest must cover `POLICY_PATHS` and the seal commit;
- this ADR's text was corrected, and the name deviation disclosed;
- nine tests were added:
  - the attempt marker is on disk before each request;
  - expiry during the marker means no request is made;
  - a provider failure after expiry is INCOMPLETE;
  - a DQ failure keeps the source and the report;
  - a bar on the window date is UNEVALUABLE;
  - New York midnight stamps and the 18:00Z early close still COMPLETE;
  - storage errors propagate;
  - costs reconcile;
  - the synthetic API refuses a symlink alias of the root.
- one Hypothesis property was added: the exact screen sign agrees with the native accounts away
  from ties.

The reviewer confirmed that dates are safe across DST: the DQ range check is
[2026-12-14, 2027-03-18) and holiday gaps only warn. A data-engineer conformance review remains
open, and is required before 2027-03-18.

## How to reverse

Delete the module, its CLI and its tests before 2027-03-18. ADR-442 then has no evaluator and
would be recorded as EXPIRED, so reversal needs a replacement evaluator ADR first.
