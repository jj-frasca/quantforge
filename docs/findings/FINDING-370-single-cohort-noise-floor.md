# FINDING-370: one 63-session cohort can only tell an excess of about 3–4% from random picking

- **Date:** 2026-12-08
- **Status:** A calibration with a frozen protocol (`docs/evidence/FINDING-370/contract.md`, commit
  `4c74c14b8`). It has no decision rule, but it fixes a **binding reporting rule** for ADR-418 and
  ADR-442.
- **Evidence:** `docs/evidence/FINDING-370/result.json.gz`. The runner's SHA-256 is `245e9ca7…570d`,
  matching the frozen file, and `repo_head` is `4c74c14b8`.
- **Inputs:** the 468 ADR-442 eligible symbols (only the symbols were read; no selection, score or
  rank), with yfinance adjusted closes from 2015-01-02 to 2026-11-30. All of it predates both
  cohorts' holding windows.
- **Related:** ADR-418, ADR-442, ADR-444, ADR-447

## Result

- There are 46 non-overlapping windows of 64 closes (2015-03-18 to 2026-11-30), each with 428–466
  available symbols. Each window used 2,000 random 20% subsets.
- 2 of the 468 symbols returned no data from yfinance (AES, TECH). They are simply absent from
  every window.

| Quantity (63-session excess over eligible EW) | Value |
|---|---|
| σ of random-subset excess, median over windows | **1.21%** |
| σ, 10th–90th percentile over windows | 0.99% – 2.08% |
| σ, median of the latest 8 windows (2025-02 to 2026-11) | 1.61% |
| Critical excess, one-sided α = 0.05 (1.645 σ), all windows | **1.98%** |
| Minimum detectable effect at 80% power (2.487 σ), all windows | **3.00%** |
| Critical excess / MDE at the recent-regime σ | 2.65% / 4.01% |

## Reading

- The literature's quality and value premia are a few percent **a year**, roughly 1% per 63
  sessions. That is about a third of the MDE. **A single cohort of either ADR is very unlikely to
  separate a real premium of that size from luck.** The test is underpowered by design, which
  both ADRs already concede ("an economic lead, not alpha"). This finding puts a number on it.
- These numbers are a **lower bound** on the noise. A real top-quintile cohort carries systematic
  sector, size and factor tilts that random draws average away. The contract states this.
- About 9 independent cohorts would be needed for the standard error of their mean excess
  (σ/√n) to fall to ~0.4%. That is the level at which a 1% quarterly premium reaches α = 0.05
  with 80% power. A program that wants an answer needs a **series** of sealed cohorts, or a
  point-in-time historical panel, not more single looks.

## Binding reporting rule (from the contract)

When the ADR-418 (2027-02-11) or ADR-442 (2027-03-18) excess over EW is reported, it must be shown
next to the critical excess (1.98%; 2.65% at the recent-regime σ) and the MDE. An absolute excess
below the critical excess is reported as **"indistinguishable from a random selection of the same
size"**. This adds context and does not change either ADR's own pre-registered reading.

## What this does NOT establish

- Anything about the sign or size of the quality-value premium in this universe.
- Noise for SPY or cash comparisons. Those are a different variance, dominated by market beta.
