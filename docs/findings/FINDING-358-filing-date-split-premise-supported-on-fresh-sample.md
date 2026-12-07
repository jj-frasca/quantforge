# FINDING-358: Filing-date split premise SUPPORTED on a fresh sample

- **Status:** Pre-registered check complete; ADR-429 may proceed (revised to clean splits)
- **Date:** 2026-12-07, autonomous Claude session #370
- **Scope:** Property of EDGAR filings and yfinance split events; not an economic trial
- **Related:** ADR-429, FINDING-356/357

## Question

Is 10-K EPS for a period in the split basis of its own filing date? Concretely: EPS filed
before a split's ex-date should differ from EPS for that period filed on or after it by the
split ratio. FINDING-357 returned NOT_SUPPORTED on an inspected sample and set three
conditions for a retry. This check meets all three.

## Protocol

Frozen in `972bb136a` before any fetch, with pre-run review changes applied
(`docs/evidence/FINDING-358/`). Sample: the first 450 hash-ordered pool names never used by
FINDING-356/357, excluding ADR-418 issuers by CIK and dashed share classes. Only **clean
splits** count: `r` or `1/r` within 0.5% of `p/q`, `q ≤ 4`. Each pair is counted once.
Classification uses three classes on log distance with `h = |ln R|/2`. Pre-stated verdict:
INCONCLUSIVE below 20 pairs, 8 issuers, or above 10% failures; SUPPORTED at ≥90% of pairs
and ≥90% of issuers restated.

## Result

| | Value |
|---|---:|
| Sample / with a clean split | 450 / 188 |
| Evaluable pairs / issuers | 111 / 65 |
| Pairs restated / unrestated / other | 103 / 7 / 1 (**0.928** restated) |
| Issuers majority-restated | 60 / 65 (**0.923**) |
| Fetch failures; excluded non-clean pairs | 0; 1 |

**Verdict: SUPPORTED.** The margin is thin: two more failing issuers would drop the issuer
rate to 89.2%. FINDING-357's NOT_SUPPORTED stands for its own sample; this is a separate,
disjoint, pre-registered check. Its designer had seen FINDING-357's results.

## Exploratory reading of the 8 non-restated pairs (not pre-registered)

| Issuer | yfinance event | Reading |
|---|---|---|
| VIAV | 1.758 on 2015-08-04 | Timing matches JDSU's Lumentum spin-off, a spin-off adjustment rather than a split. 1.758 passed the clean filter as about 7/4. |
| SAFE (2 pairs) | 0.16 on 2023-03-31 | Timing matches the iStar/Safehold merger exchange ratio, not a split. |
| ANAB (2 pairs) | 1.5 on 2026-04-20 | Unexplained. EDGAR's 1:7 tag refers to a 2017 event. The after-row (filed 2026-09-21) may be an amendment, as with JRSS. |
| JRSS (2 pairs) | 0.1 on 2023-06-30 | The after-row is a 10-K/A whose EPS is unchanged. Amendments may not restate. |
| KLXE ("other") | 0.2 on 2020-07-28 | A genuine 1:5 split (EDGAR's tag of 0.2 confirms it). The after-row EPS of −21,610,000 is an EDGAR tagging error. |

The event readings are [ASSUMPTION]s from dates and ratios. They were not checked against
each issuer's 8-K. Even so, the pattern is clear: almost every failure is a yfinance
"split" that was not a split, plus one amended filing and one EDGAR tagging error. None is a
genuine split that a correctly tagged original 10-K failed to restate.

## Consequences for ADR-429

1. The premise holds. ADR-429 can be revised to apply only **clean** splits and then be
   implemented, tests first, with review.
2. Residual risk: 2–3 of 65 issuers (VIAV, SAFE, possibly ANAB) [ASSUMPTION] carry a
   yfinance pseudo-split. ADR-429 would
   mis-scale those histories, while today **every** genuine splitter is mis-scaled. The rule
   is still a large net improvement, but the risk stays a stated limit until an EDGAR
   cross-check exists. EDGAR's `StockholdersEquityNoteStockSplitConversionRatio1` was
   present for 36 of the 65 issuers with pairs. 26 restated issuers lack it, so it cannot
   be the gate by itself.
3. A 10-K/A selected as "latest filed" may not restate for an intervening split (JRSS).
   That is an existing `_annual_facts` selection issue (FINDING-322), noted for ADR-429.

## Accounting

Zero economic trials, returns, gates or thresholds. No ADR-418 issuer fetched. $0.
**The alpha case did not improve.** The rule for one input is now validated.

Final research review: APPROVE WITH CHANGES; the wording changes above were applied.
