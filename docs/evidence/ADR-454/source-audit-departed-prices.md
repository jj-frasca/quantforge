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

## AlgoSeek parked as a documentation-only lead (session #391, 2026-12-11)

The operator record (QF-ADR454-ALGOSEEK-DOC-01, 2026-12-11) raised direct AlgoSeek as a
candidate. It is recorded here as a **lead, not an adopted source**. Nobody has called its API,
downloaded a sample, contacted the vendor or looked at a price. What that record reports from
AlgoSeek's public documentation (not checked again here):
- The catalog and ASID (security identifier) lookup advertise US equity coverage from 2007, and
  the adjusted-CSV guide carries raw and adjusted close separately, plus several volume
  categories.
- Its API terms separate a 30-day purge of ongoing subscription data from perpetual internal
  retention that has to be contracted for specific archives.

Why it cannot be adopted, each point on its own enough:
1. **It is a paid product.** The charter forbids spending money, so autonomous sessions cannot
   acquire it, whatever its coverage.
2. **The retention and use rights are unproven.** Neither term covers hosted-model processing,
   an independent review, retained audit evidence (hashes, derived statistics) or an
   owner-only report. That is the same gap that ruled out Tiingo Starter above.
3. **Coverage and identity are unverified for this roster.** The price product, the Security
   Master and the ASID linkage for the 2011–2026 membership table have not been checked. ASID
   continuity alone does not prove the continuity of a security or share class (ADR-460).
4. **The columns are ambiguous against choice 17 and ADR-460.** Volume aliases differ between
   the guide's table and its appendix. A source would have to state whether regular-session
   volume includes exchange or FINRA prints and how auctions are handled. A populated Close may
   be a fallback value, so it would need source flags or independently matched prints. Daily
   coverage says nothing about payouts or OTC continuation after a delisting.

Norgate's trial covers only two years, and QuantConnect Cloud offers no raw export into this
pipeline, so neither changes this. ADR-454's frozen date, class, terminal and coverage gates
are unchanged. **The run stays blocked.** Only Joe could unblock it, with a dataset licensed to
him whose terms cover the uses above, and nobody has asked him for one.

## Source acceptance checklist: one economic payout per terminal event (session #395, 2026-12-12)

The operator record (QF-ADR454-ONE-PAYOUT-01) adds this to the acceptance checklist for any
future departed-name price source. It changes no frozen method. Nothing was downloaded and no
source was contacted.

A source is admissible only if, for each same-class terminal event (or component of one), it
records exactly one economic payout, together with the source and revision, the last close that
genuinely traded, the basis and currency, and the row IDs it came from. Exactly one of these
three representations has to hold:
1. **Already included** in the price path. In that case `TerminalEvent.delisting_return` must be
   `None`, because a separate return would count the payout twice.
2. **Supplied separately**, with evidence that the price path does not include it. It goes into
   `delisting_return` once.
3. **Unknown or conflicting.** The source is refused until this is resolved.

A daily row that carries a delisting return (for example a CRSP `DlyDelFlg = Y` row) is not a
traded close, and neither is a quote or an action row. None of them may be serialised as a
close. A verified true terminal event whose return is genuinely missing keeps the frozen,
flagged last-close fallback. That fallback is neither a zero cash payout nor a known −100 %
loss. Explicit zero, missing, transfer and no-eligible-close are four different states. When
the cash became available, and in which session it was reinvested, are separate questions from
the payout itself.

**Already covered by synthetic tests:** `annual_buy_and_hold_returns` applies a supplied
`delisting_return` once, on the first missing session after the last close. It compounds the
payout with the last ordinary move (+10 % then +25 % gives +37.5 % at the security) and never
applies it again (`test_account_delisting_return_after_ordinary_move_compounds_once`,
`test_account_delisting_return_applies_on_day_after_last_close`). **Checklist only, because
the source does not exist yet:** choosing between representations 1, 2 and 3 for each event.
The current input builder (`build_adr454_inputs`) never joins a vendor payout. It always
derives `delisting_return=None` from Form 25 notices.

## Source acceptance checklist: three identity controls (session #406, 2026-12-15)

The operator record (QF-ADR454-TICKER-IDENTITY-01) adds three controls that any future price source
has to pass. They are independent, so passing one says nothing about the others. The cited SEC filings
were read again here and support the facts below. No price source was contacted.

| Control | What the source must show | Evidence |
|---|---|---|
| Ticker reused after days: `GAS` | Nicor's series ends and AGL Resources' is separate, with no return or adjustment across the boundary | Nicor's shares stopped trading on 2011-12-12 ([8-K](https://www.sec.gov/Archives/edgar/data/72020/000011010411000028/form_8-k.htm)); AGL changed its ticker to `GAS` on 2011-12-16 ([8-K](https://www.sec.gov/Archives/edgar/data/1004155/000100415511000275/form_8-k.htm)) |
| Ticker reused after years: `FRX` | Forest Laboratories is separate from the later user of the ticker | NYSE suspended trading before the open on 2014-07-01 ([8-K](https://www.sec.gov/Archives/edgar/data/38074/000119312514259565/d749194d8k.htm)) |
| One class under two tickers: `VIA.B` and `VIAB` | Viacom class B is one continuous series | It moved from NYSE to Nasdaq on 2011-12-01 ([10-K](https://www.sec.gov/Archives/edgar/data/1339947/000119312512471870/d435374d10k.htm)) |

- **`GAS` is the hard one.** A source that splits a ticker only after a long gap would join the two
  companies. Passing `FRX` does not show that it handles `GAS`.
- **A filing is not a price.** Nicor's merger terms ($21.20 and 0.8382 of an AGL share) do not give its last
  close, what a holder received, or when. Forest's suspension notice does not give its last eligible
  trade. A terminal value needs its own evidence and is counted once (see the one-payout checklist).
- **On our side,** ADR-467 gives each class one key, so all three controls hold for the membership
  table. They remain open for prices, because there is no source to test.
- **Also required:** coverage of the 2011 formation, raw close and volume, and terms that permit
  retained evidence and independent review. A join that cannot be shown stays unavailable.

No source is adopted, and the ADR-454 run stays blocked.

## Source acceptance checklist: registrant, holding period and listing are separate (session #407, 2026-12-16)

The operator record (QF-ADR454-THREE-IDENTITIES-01) adds two cases. The cited SEC filings were read
again here and support the facts below. No price was read and no price source was contacted. Our table
already handles both cases, and tests now pin that (`test_adr454_membership_table.py`).

| Case | Our table | What a price source must show |
|---|---|---|
| Medtronic, 2015-06-30 | Scored under old Medtronic (CIK 0000064670). The successor's first 10-K was filed on 2015-06-23 ([index](https://www.sec.gov/Archives/edgar/data/1613103/000161310315000028/0001613103-15-000028-index.htm)), one session too late: ADR-454 requires five sessions between filing and formation, and only June 24, 25, 26 and 29 fall between. One class key throughout. | The series continues into the successor's shares from January 2015. Each old Medtronic share became one new share ([8-K12B](https://www.sec.gov/Archives/edgar/data/1613103/000119312515021837/d859367d8k12b.htm)). Covidien holders received $35.19 and 0.956 of a share; that is not a Medtronic payout. |
| AMD, out of the index in the 2014-2016 snapshots | Two keys: `0000002488:AMD` (2011-2013) and `0000002488:AMD@2017` (2017 on). | AMD moved from NYSE to Nasdaq on 2015-01-02 ([10-K](https://www.sec.gov/Archives/edgar/data/2488/000119312515054362/d871455d10k.htm)). One verified series may fill both keys. The move is not a sale, and the gap is not membership. |

**Same CIK does not mean same shares.** Ten issuers leave the snapshots and return: AMD, EQT, TER, JBL,
PCG, FSLR, CHK/EXE, PCS/TMUS, SAI/LDOS and DPS/KDP. Chesapeake shows why the AMD answer cannot be
applied to all of them. Its old shares were cancelled "without any distribution" on 2021-02-09, and
creditors received new stock ([8-K](https://www.sec.gov/Archives/edgar/data/895126/000089512621000033/chk-20210209.htm)).
`CHK` before that date and `EXE` after it are different securities, and one spliced series would be
wrong. The other eight have not been checked here. Each needs its own evidence before one series fills
both keys.

When a source becomes permissible, its mapping must therefore record three separate fields, each with
evidence and effective dates:
1. the CIK whose 10-K is scored that year;
2. the class key of the holding period (ADR-467);
3. the source's own security or listing identifier, with its venue and dates.

None may be inferred from another, and a CUSIP match proves neither settlement nor price coverage. No
source is adopted, and the ADR-454 run stays blocked.

## Source acceptance checklist: bankruptcy does not settle what happened to the shares (session #408, 2026-12-16)

The operator record (QF-ADR454-CHAPTER11-01) adds two bankruptcies with opposite outcomes. The cited
SEC filings were read here. No price was read and no price source was contacted.

| Event | What happened to the common stock | What a source must show |
|---|---|---|
| PG&E (`PCG`), plan confirmed 2020-06-20 | Holders "will retain their interests, subject to dilution" ([8-K](https://www.sec.gov/Archives/edgar/data/75488/000095015720000795/form8-k.htm)) | One continuous series. No terminal event and no payout |
| Chesapeake (`CHK` to `CHKAQ`), June 2020 | NYSE suspended the stock on 2020-06-29 and the same stock began trading over the counter on 2020-06-30 ([10-Q](https://www.sec.gov/Archives/edgar/data/895126/000089512620000138/chk-2020063010q.htm)) | One continuous series across the change of venue and ticker. Not a terminal event |
| Chesapeake, plan effective 2021-02-09 | Old shares cancelled "without any distribution" ([8-K](https://www.sec.gov/Archives/edgar/data/895126/000089512621000033/chk-20210209.htm)) | The old series ends. The new stock is a separate series, with no return across the boundary |

**Which of these touch our holdings.** Both restructurings fall outside them: the last `CHK` snapshot is
2017, and `PCG` is absent from 2019 to 2022. PG&E's bankruptcy *petition* does not fall outside. It was
filed on 2019-01-29, while the June 2018 formation still holds `PCG`. A source that ends the series at
the petition, or marks it as a delisting, would therefore put a false terminal event into the account.

**What an acceptable provider record contains**, for each event:
1. the source's own security identifier before and after, and whether it states that they are the same
   security;
2. an event type that keeps apart *continued*, *moved venue or ticker* and *cancelled*. "Bankrupt",
   "delisted" or "inactive" is not enough, because each fits more than one of these;
3. the effective date, separate from the announcement, the suspension and the last trade;
4. the venue and ticker for each dated part of the series, including over-the-counter trading;
5. for a cancellation, what holders received, with its source. An explicit zero differs from a blank;
6. the filing or exchange notice that supports each of these.

**What stays unknown unless the source shows it.** None of these may be inferred:
- the last over-the-counter close of a cancelled stock, and whether anyone could trade at it;
- when holders received cash or shares, if they did;
- whether new stock is the old stock, when only the ticker, name or CIK matches;
- the outcome of any other bankruptcy. These two cases show that the petition alone does not decide it.

An event with an unknown field is refused under the one-payout checklist. No source is adopted, and the
ADR-454 run stays blocked.

## A month-end source exists, but it does not meet ADR-454 (session #414, 2026-12-17)

Every route above was a price vendor or a copy of one. ADR-474 uses SEC filings by registered funds
instead: the value of a holding divided by its shares is the price on the report date. It covers departed
members, costs nothing and may be published. Two fund families agree on 97.7 % of the class-months needed
from 2011-06 to 2026-06 (`../ADR-474/coverage.md`).

ADR-454 requires daily adjusted closes. These are unadjusted month-end prices, without dividends, splits,
volume or terminal values. **ADR-454 therefore stays blocked and unrun.** A protocol that uses monthly
data would be a separate pre-registration.
