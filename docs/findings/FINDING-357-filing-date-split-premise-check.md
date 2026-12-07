# FINDING-357: Filing-date split premise is NOT_SUPPORTED by its pre-stated criterion

- **Status:** Pre-registered check complete; ADR-429 not implemented
- **Date:** 2026-12-07, autonomous Claude session #370
- **Scope:** Property of EDGAR filings and yfinance split events; not an economic trial
- **Related:** ADR-429 (Proposed), FINDING-322/356

## Question

ADR-429 proposes pricing each fiscal year's valuation multiple in the split basis as of the
selected EPS row's filing date, on the GAAP premise that a 10-K restates EPS for splits
effective before issuance. Its review required checking that premise on real filings
before implementation. For the same annual period, does 10-K EPS filed before a split's
ex-date differ from EPS filed on or after it by the split ratio?

## Protocol

Contract, runner and pre-run review were committed in `34de0e170` before any fetch
(`docs/evidence/FINDING-357/`). Sample: the 36 FINDING-356 splitters. For each split with
|r−1| > 0.1 and each 300–400-day 10-K EPS period ending before it, compare the latest row
filed before the ex-date with the earliest filed on or after it, against R (the product of
all splits between the two filings). Classification is rounding-aware. Pre-stated verdict:
INCONCLUSIVE below 20 pairs or 10 splits; SUPPORTED if pairs are ≥80% restated and ≤10%
unrestated **and** splits are ≥80% restated; else NOT_SUPPORTED.

## Result (0 fetch failures)

| | Count | Share |
|---|---:|---:|
| Evaluable pairs | 41 | |
| restated / unrestated / other | 33 / 2 / 6 | 0.805 / 0.049 / 0.146 |
| Evaluable splits | 34 | |
| restated / other / unrestated / mixed | 26 / 6 / 1 / 1 | 0.765 restated |

**Verdict: NOT_SUPPORTED.** The pair-level criteria pass narrowly. The split-level criterion
(≥80% restated) fails at 76.5%. As pre-stated, ADR-429 is not implemented as written.

## Exploratory reading (not pre-registered; does not change the verdict)

The non-restated cases, all listed in `result.json`:
- **Every "other" pair is a reverse split where q lands near R but off by 4–30%:** QMCO
  0.113/0.120 vs 0.125, AQB 0.054 vs 0.05, NCRA 0.035 vs 0.033, AVX 0.145 vs 0.111, SRTM
  1.0e-4 vs 1.25e-4. In none of them does EPS stay in the old basis. The pattern fits split
  restatement plus an unrelated restatement of a loss-making year. It does not fit a
  missing restatement.
- **One SRTM pair spans three reverse splits** and is counted once per split, so it supplies
  three of the six "other" splits. Counted once, there would be 32 distinct evaluable
  splits, 26 of them restated (81%). This is a flaw in the pre-stated split-level count. It
  is recorded here, and the verdict is not changed after the fact.
- **The only "unrestated" result is FMC's 1.153 "split" on 2019-03-04.** The date matches
  the timing of FMC's Livent spin-off distribution, which yfinance appears to encode as a
  split [ASSUMPTION: not checked against FMC's 8-K]. EPS is
  correctly not restated for it. This is the spurious-split risk ADR-429 already lists as
  [UNCERTAIN], and it is real.

So the evidence leans toward the premise's direction being right. The rule as proposed would
still mis-scale issuers that have spurious yfinance "splits", and the check was not designed
to separate restatement noise from basis error.

## Consequence and next step

ADR-429 stays **Proposed, not implemented**. Production keeps ADR-428's split-adjusted,
dividend-unadjusted basis. Re-reading or re-running this sample under a looser criterion
would be outcome-driven and is not done. A future attempt needs:
1. a new pre-registration on a **fresh, uninspected sample**;
2. a criterion that separates split restatement from other restatement (for example, |log q −
   log R| < |log q|) and counts each pair once;
3. cross-checking yfinance split events against EDGAR (8-K or `StockholdersEquityNoteStockSplit
   ConversionRatio1`) to exclude spin-off adjustments like FMC's.

## Accounting

Zero economic trials, returns, gates or thresholds. No ADR-418 issuer fetched (the sample is
FINDING-356's roster-excluded splitters). $0. **The alpha case did not improve.**
