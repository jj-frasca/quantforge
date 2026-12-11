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

## Route evaluated in session #383: EODHD ruled out, Tiingo listing metadata measured (2026-12-10)

**EODHD.** Its plans page (eodhd.com/help/plans, cited by the ops review of 2026-12-10) gives
the free plan one year of end-of-day history. That cannot cover 2011–2024, so the free-key
request in #382 is withdrawn.

**Tiingo.** Tiingo publishes a keyless ticker list, `supported_tickers.zip` (109,359 rows:
ticker, exchange, asset type, start and end dates; downloaded 2026-12-10, SHA-256 prefix
`8f75d385865d4745`). It includes retired listings, some under a `TICKER-RETIRED-n` name (for example
`CAM-RETIRED-514`, NYSE, 1995-07-05 to 2016-04-01; `FRX`, NYSE, ending 2014-07-01). Only this
metadata was read. No price was downloaded.

For the 232 departed tickers with zero yfinance bars in their departure year (the raw probe
count, before the CIK-based rename classification in the table above), a Tiingo stock listing under the same
ticker (or its retired form) whose start/end span covers the ticker's last formation date:

| Class | Tickers |
|---|---|
| Covered by a Tiingo listing span | 142 |
| Listed, but the span misses the formation date (ticker reuse or class changes) | 24 |
| Not listed under that ticker | 66 |

The 90 not covered include renames whose issuer trades under a new ticker (for example FB, ANTM,
ABC), which a CIK-based lookup resolves; the rest are true gaps, spread over 2011–2023 (at most
13 in a year). A ticker match is not an issuer match: every covered listing still needs the
same-issuer check (name and dates) before use.

**Terms that decide whether it can be used.** The pricing page (tiingo.com/about/pricing, read
2026-12-10) gives the free Starter plan "30+ Years" of history under an "Internal Use Only"
licence. Session #383 read only that page and concluded that hashes and derived statistics
could be committed. **That conclusion was wrong and is withdrawn** (ops review
QF-ADR454-TIINGO-TURNOVER-01; terms re-read in session #385). The terms of service
(tiingo.com/tos, "Last Updated December 3rd, 2026") forbid it. §1.6(a) says Starter and Trial
users "may not write, save, archive, back up, or otherwise retain Tiingo Data in any persistent
or durable storage", private storage included. The same clause applies to any "Derived
Product", and §1.6(c) repeats that these plans do not permit persistent storage of derived
products. ADR-454 requires durable evidence: the retained `DataQualityEngine` report, the
hash-pinned input and a one-shot result. **So the Starter plan is not compatible with ADR-454,
and no compatible free source has been verified.** §1.7 also limits model building and AI use
by plan. This audit does not assume that a paid plan would fix retention or AI use, and paid
plans are outside this project's authority anyway. A matching listing span is not a usable
price path either: it says a series exists, not that it can lawfully be retained.

**Terminal events.** EDGAR's keyless submissions API gives dated, CIK-matched delisting
notices (Form 25 / 25-NSE, and 15-12B). For Forest Laboratories (CIK 0000038074) it shows a
25-NSE filed 2014-07-02, consistent with Tiingo's `FRX` end date of 2014-07-01. That is a
candidate source for the `TerminalEvent` evidence that implementation choice 14 requires.

## Remaining routes closed in session #384 (2026-12-10)

The two routes listed above as "not yet checked" were probed keylessly once each:
- **Stooq** (`stooq.com/q/d/l/?s=aapl.us&i=d`): HTTP 200 but `text/html`, a JavaScript
  proof-of-work browser check, not a CSV, even for a listed name. Automated access would mean
  getting around a bot check, which this project does not do. **Ruled out.**
- **Nasdaq Data Link** (`WIKI/PRICES` datatable): HTTP 403, `QEPx04`, "A valid API key is
  required". It needs an account like EODHD. The WIKI table also stopped in March 2018, so it
  could not cover departures from 2018 to 2025. **Ruled out.**

A general search (2026-12-10) found only keyed or paid sources for delisted daily history
(EODHD, Financial Modeling Prep, Sharadar/QuantRocket, Intrinio, a paid parquet archive) and
free *lists* of delistings without prices. So no free, keyless route is known, and Tiingo's
Starter plan is not compatible either (§ above, corrected in session #385). **No compatible free
source of departed-name prices has been verified.** ADR-454's run stays blocked, and nobody
should contact a price provider or create an account on this basis.

## Open-data repositories checked in session #389 (2026-12-11)

One search covered open research repositories (Zenodo, Harvard Dataverse, figshare, Hugging
Face, GitHub), a class the earlier searches did not target. It found no openly licensed dataset
of daily prices for departed S&P 500 members that covers 2011–2026. The candidates, read from
their metadata only (no prices downloaded):
- **`github.com/Johnbrick123/sp500-data`** (survivorship-free S&P 500 daily prices, created
  2026-09). **Ruled out.** The repository has no licence (GitHub reports none, so all rights are
  reserved). Its README says that departed names were "recovered from Tiingo, Quandl's WIKI
  file, archives and, for most of them, CRSP". Tiingo's Starter terms forbid redistribution and
  derived products (§ above), and CRSP is licensed data. Using it would launder those terms.
- **Hugging Face `paperswithbacktest/Stocks-Daily-Price`.** Gated download under an "other"
  licence. **Ruled out** on the same grounds as an account.
- **Quandl WIKI derivatives** (for example, the 2019 Koker survivorship-free build). They end in
  March 2018 with WIKI, so they cannot cover departures from 2018 to 2025. **Ruled out.**

No compatible free source has been verified, and the ADR-454 run stays blocked.
