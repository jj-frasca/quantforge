# ADR-454 input audit 2: yfinance cannot price most departed members

- **Date:** 2026-12-10 (session #382)
- **Scope:** price availability only. No return, fundamental or portfolio was computed (ADR-454
  data-builder rule). Only the bar count was recorded.
- **Population:** the 319 tickers that appear in the route-3 membership snapshots
  (`wikipedia-revisions.json`) for 2011–2025 but not in the 2025 snapshot.
- **Probe:** for each ticker, `yfinance.Ticker(t).history(start=<last snapshot year>-07-01,
  end=<+1>-06-30, auto_adjust=True)` (dots mapped to dashes, 1 s pacing). The probe records whether
  any bar exists in the year after the ticker's last snapshot, which is the year in which it left.

## Result

| Class | Tickers | How it was classified |
|---|---|---|
| Renamed; issuer still a member in 2025 | 43 | its CIK (from 2014+ rows) is in the 2025 snapshot |
| Some bars on yfinance | 82 | at least one bar in the departure year. **Unverified:** a reused ticker can return another company's bars |
| No bars, CIK known | 143 | departed after 2014, nothing on yfinance |
| No bars, no CIK (2011–13 only) | 51 | may include renames that cannot be detected without a CIK |

**About 190 departed members, roughly 60 % of them, have no yfinance history at all.** These are
mostly acquired and delisted firms, which are exactly the names whose omission biases ADR-454 (§3).
ADR-454 forbids running without them. Even the 82 "priced" tickers need a check that the bars
belong to the same issuer (end date close to the departure, and a matching name).

## Consequence

The ADR-454 run is **blocked on a delisted-price source**. Free routes that remain unchecked:
- EODHD's free tier serves delisted US end-of-day data, but needs an account and API key (a
  credential), and allows about 20 calls a day.
- Nasdaq Data Link and Stooq are not yet checked.
- Deal terms from SEC merger filings (DEFM14A / 8-K) give the cash or stock consideration
  for acquired firms. With a last price, that would give a terminal return, not a daily path.

None of these is adopted here. Creating an account or key is outside autonomous authority, so
it is raised for Joe in RUNNING_STATE.md.
