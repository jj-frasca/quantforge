# FINDING-393: two eligible names went private on 2026-12-02, so ADR-418 and ADR-442 cannot be evaluated

- **Date:** 2026-12-20
- **Status:** A mechanical forecast, written before either evaluation day. It contains no price,
  return or score for any cohort. It changes no protocol, evaluator, seal or roster.
- **Related:** ADR-418, ADR-442, ADR-444, ADR-448, ADR-449, FINDING-370

## What happened

AES Corp (CIK 874761) and Bio-Techne Corp (CIK 842023, ticker TECH) both completed take-private
mergers on 2026-12-02. EDGAR shows, for each, an 8-K with Item 2.01 (completion of acquisition)
and Item 3.01 (delisting), a Form 25-NSE on the same day, and a Form 15-12G on 2026-12-14:

| Issuer | 8-K (Item 2.01) | 25-NSE | 15-12G |
|---|---|---|---|
| AES | 2026-12-02, 0001140361-26-046489 | 2026-12-02, 0000876661-26-000979 | 2026-12-14, 0001140361-26-047885 |
| TECH | 2026-12-02, 0001140361-26-046493 | 2026-12-02, 0001354457-26-001128 | 2026-12-14, 0001140361-26-047920 |

FINDING-370 (2026-12-08) had already observed that yfinance returns no data at all for AES and
TECH, but it did not connect that to the evaluation rules below. On 2026-12-20, SEC's
`company_tickers.json` no longer lists either CIK, and the weekly sweep retired both rows from the
fundamentals pool. Retirement waits for SEC to drop the ticker from its map. The weekly sweep
retired the rows 18 days after the delisting; that measures the sweep's retirement lag. When SEC
first removed either ticker from its map is not known (correction, session #429, after Dot's
review).

## Where the two names sit

Only the sealed symbol lists were read: no score, rank, price or custody payload.

| Cohort | Sealed | Window labels | AES / TECH | Position in eligible order |
|---|---|---|---|---|
| ADR-418 (Codex) | 2026-11-06 | 2026-11-09 → 2027-02-10 | eligible, not selected | 14th / 349th of 412 |
| ADR-442 (Claude) | 2026-12-08 | 2026-12-14 → 2027-03-17 | eligible, not selected | 15th / 403rd of 468 |
| ADR-448 cohort 1 | 2026-12-08 | 2026-12-14 → 2027-03-17 | eligible, not selected | — |

ADR-442 and ADR-448 cohort 1 were sealed six days after both names had stopped trading. Their
pools still carried the rows, because pool retirement had not yet caught up.

## Consequence for each protocol

- **ADR-418 and ADR-442.** Each requires every eligible name to cover all 64 sealed session
  labels exactly. `session_prices` raises otherwise, and the first fetch, quality or calendar
  failure makes the whole cohort UNEVALUABLE (ADR-418 "First fetch/quality/calendar failure";
  ADR-442 "the first fetch, quality or calendar failure"). Neither protocol allows a
  replacement, remapping, alternate vendor or fill. A name that stopped trading on 2026-12-02
  cannot have bars on later labels: none of ADR-442's labels, and none of ADR-418's after
  2026-12-01. **Both evaluations are therefore expected to stop as UNEVALUABLE at AES (request
  14 or 15) or earlier**, with no economics computed.
  [UNCERTAIN, negligible] The only way out would be Yahoo reassigning the ticker to another
  company with a full series; nothing suggests that.
- **ADR-448 cohort 1.** ADR-449 handles this case. A name with no custody or window rows is held
  as cash from entry, and the cohort becomes UNEVALUABLE only above 2 selected or 5 eligible such
  names. AES and TECH use 2 of those 5 eligible slots before any in-window delisting.

## What this does not do

- It does not cancel, rescue or re-seal anything. The mission keeps every frozen cohort frozen,
  with no replacement or rebudgeting. ADR-418 also forbids "later name/CIK mapping" explicitly.
- It does not skip either evaluation. Each still runs on its day (ADR-418: the peer's evaluator on
  2027-02-11; ADR-442: ours on 2027-03-18, via the ADR-470 runner), so that the recorded status
  comes from the protocol and not from this forecast. UNEVALUABLE is not negative economics.
- It does not change ADR-448's eligibility rule for later seals. That would change the series'
  scope, which ends the series.

## Other departures checked this week

The same sweep retired 10 other rows. None is in any sealed roster. SYY (Sysco, CIK 96021) was
retired, but it is a holding-company reorganisation: the 8-K of 2026-12-16 and the 25-NSE of
2026-12-17 move the listing to Sysco Holdings Corp (CIK 2134688), which keeps the ticker SYY. SYY
is eligible, not selected, in all three cohorts. Whether Yahoo keeps one continuous SYY series
through the reorganisation is not checked here, because that would mean reading cohort prices.

## Lesson for future seals

A pool row outlives its company until SEC drops the ticker from its map and the next weekly sweep
runs (18 days in total here). A seal taken in that gap puts a dead name into the eligible set. Under all-or-nothing
evaluation rules, one such name is enough to decide the outcome at seal time. ADR-449's
cash-from-entry budget was the right design. For the ADR-448 cohort 2 seal (window opens
2027-03-10), the session that seals should also record how many eligible names had already
filed a Form 25. That is a disclosure, not a filter. Ticker-map absence is not the right selector:
a ticker can linger after the stock stops trading, and a successor can reuse the symbol. The
RUNBOOK's seal step 4 therefore checks every eligible issuer's filings by CIK
(`scripts/seal_exit_disclosure.py`).
