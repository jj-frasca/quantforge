# ADR-454 input audit 1: the free S&P 500 membership history fails a count check

- **Date:** 2026-12-10 (session #382)
- **Scope:** membership integrity only. No price, fundamental or portfolio was computed (ADR-454
  data-builder rule).
- **Source:** `hanshof/sp500_constituents`, file `sp_500_historical_components.csv` (MIT; repo last
  pushed 2025-08-24; rows 1996-01-02 to 2025-08-23). The file was downloaded on 2026-12-10, with
  SHA-256 `02f37a12c11f82218fce422ecf7d95fae1074bd96e664c262a5ea42c120d5fe9`. It is not committed.
  The README says it is built from Wikipedia by `sp500.py`.

## Check

The index holds about 500 names (more than 500 lines, because of dual share classes). This table
gives the number of distinct tickers on the last row on or before each ADR-454 formation date:

| Formation year | Row used | Tickers |
|---|---|---|
| 2011 | 2011-06-30 | 447 |
| 2012 | 2012-06-29 | 455 |
| 2013 | 2013-06-27 | 459 |
| 2014 | 2014-06-24 | 464 |
| 2015 | 2015-06-30 | 465 |
| 2016 | 2016-06-27 | 479 |
| 2017 | 2017-06-26 | 489 |
| 2018 | 2018-06-26 | 496 |
| 2019 | 2019-06-07 | 496 |
| 2020 | 2020-06-22 | 501 |
| 2021 | 2021-06-04 | 501 |
| 2022 | 2022-06-28 | 498 |
| 2023 | 2023-06-30 | 503 |
| 2024 | 2024-06-30 | 503 |
| 2025 | 2025-06-30 | 503 |

Spot checks passed: TSLA first appears on 2020-12-21 (its announced inclusion date), and FB is
replaced by META by 2024.

## Reading

The shortfall grows the further back the table goes: about 53 names (≈ 11 %) are missing in 2011,
and the gap closes around 2020. That is the pattern of a list rebuilt **backwards from today's
membership through a change log with gaps**. A name that left the index without a logged removal
never shows up in earlier years. Those are disproportionately acquired, merged and delisted firms,
**the exact names whose omission causes survivorship bias**, so the gap cannot be treated as random
missingness.

The file also carries tickers only, with no CIK. Ticker reuse and renames (for example FB → META,
SQ → XYZ) would need a dated ticker → CIK map before ADR-454's one-line-per-issuer rule can apply.

## Consequence

This source **does not meet ADR-454 §3** ("membership as of each formation date") for 2011–2019.
Running on it would be a survivorship-conditioned run, and ADR-454 forbids that. Routes still
open, none evaluated yet: a Wikipedia revision-history rebuild (each year's page snapshot instead
of the change log), `unliftedq/index-constitution`, and SEC/S&P index-announcement press releases
to fill the missing changes. Any route needs this same count check, plus a known-change check,
before a data ADR adopts it.

## Route 2 checked the same day: `unliftedq/index-constitution`

- **Source:** `history/sp500.csv` (symbol, name, opt-in, opt-out; 889 rows) and `latest/sp500.csv`
  (503 rows), downloaded on 2026-12-10 from the repo (MIT; last pushed 2026-10-23). SHA-256:
  `6823181de5fbb85cddfdf2484a1cf6b557f44ea01be04bbea7bedeb8a6367dd2` (history) and
  `ece922bf7973408dbd705d606857f9e11c5ffb66c666cf31b124976a7421c995` (latest). Neither is
  committed. No code from the package was run; only the CSVs were read.
- **Count check** (union of history and latest rows whose interval contains 30 June):
  492, 494, 495, 495, 497, 499, 502, 502, 504, 504, 504, 502, 502, 502, 503 for 2011–2025.
  **It passes to within about 2 %**, where the first route was short by about 11 %.
- **Known-change spot checks passed:** Dell out on 2013-10-29 and back on 2024-09-23 as Dell
  Technologies. Heinz out on 2013-06-06. Meta in on 2013-12-23 (as FB). Netflix in on 2010-12-20.
  Tesla in on 2020-12-21. Monsanto out on 2018-06-07. Time Warner out on 2018-06-20. Celgene out on
  2019-11-21. Block (XYZ) in on 2025-07-23.
- **Defect found:** opt-in dates earlier than the source's horizon are filled with a placeholder,
  1976-07-01. That date is used even for firms that did not exist then (Monsanto was spun off in
  2000; Celgene joined in the 2000s). For a 2011+ window this only matters if a placeholder hides
  a firm that **joined after 2011-06-30**. A data ADR must test that, for example by checking every
  placeholder name against an independent 2011 constituent snapshot (an archived Wikipedia
  revision of "List of S&P 500 companies" from mid-2011).
- **Still missing for ADR-454:** symbols only, with no CIK. Symbols are current or last-used
  tickers (FB appears as META). A dated ticker → CIK map is needed. SEC's `company_tickers.json`
  covers only current filers, so delisted names need another route, for example EDGAR full-text
  or company search by name.

## Route 2 cross-checked against a contemporaneous snapshot: it fails at the name level

The placeholder check was run against Wikipedia's "List of S&P 500 companies" **as of revision
436893107 (2011-06-29T18:07:52Z)**. The raw wikitext is 94,752 bytes, SHA-256
`45832527f049248593ce65c8ea53eaafe6e8f0ac2dc62b876870b0382138f60e`, and it lists 497 distinct
tickers. On 2011-06-29, 452 of route 2's 493 symbols match that snapshot exactly. Most of the
remaining differences are renames (ABC→COR, BBT→TFC, BK→BNY, PCLN→BKNG, WAG→WBA, and so on).
Some are not:

- **Long-standing members dropped by wrong opt-in dates.** Route 2 adds Dominion (D) on
  2016-11-30, Freeport-McMoRan (FCX) on 2011-07-01, Humana (HUM) on 2012-12-10, Sempra (SRE) on
  2017-03-17 and T. Rowe Price (TROW) on 2019-07-29. All five were already in the 2011 snapshot,
  so route 2 leaves them out of the early formations.
- 9 of its 179 placeholder (1976-07-01) members are not in the 2011 snapshot. Some of these are
  renames, but each needs checking.

The near-500 counts hide these errors, because placeholder rows fill the gap. **Route 2 fails
ADR-454 §3 for the early years as well.** A count check alone is not enough. Any membership
source also needs a name-level comparison against a contemporaneous list.

## Verdict and recommended route

Neither free reconstructed history meets ADR-454 §3. The most credible free route is **route 3:
contemporaneous Wikipedia revisions**. For each formation date, use the last revision of "List of
S&P 500 companies" on or before it, by revision id and SHA-256. The list is then what the page
said at the time, not what a later reconstruction assumes. Its limits must be stated in the data
ADR: the source is crowd-edited, may lag the real index by days, and gives tickers, not CIKs.
The 2011 snapshot's 497 names look plausible. A data ADR should still spot-check each year's
snapshot against S&P's own announcement of known changes.

Delisted-name prices remain the hard blocker regardless of the membership route.

## Route 3 measured: contemporaneous Wikipedia revisions, 2011–2025

For each year, this route takes the last revision on or before 30 June 23:59:59 UTC. (ADR-456
later moved the cutoff to the formation close, which re-pinned 2012 and 2014; see that ADR and
the `superseded` fields in `wikipedia-revisions.json`. The table below is the original
measurement.) Revision ids,
timestamps, byte counts and SHA-256s are in `wikipedia-revisions.json`, next to this file. The raw
pages are not committed, because they can be refetched by revision id and checked against those
hashes. The table rows are parsed between the component-stocks heading and the "Recent/Selected
changes" heading. Each row's ticker comes from its `{{NyseSymbol|X}}` / `{{NasdaqSymbol|X}}`
template, which are the only two templates used in all 15 revisions, and its CIK from any
10-digit number in the row.

| Year | Revision | Tickers (distinct) | Rows with a CIK |
|---|---|---|---|
| 2011 | 436893107 | 497 | 2 |
| 2012 | 500104048 | 500 | 4 |
| 2013 | 560385556 | 500 | 5 |
| 2014 | 615063327 | 501 | 501 |
| 2015 | 669156533 | 502 | 502 |
| 2016 | 727141812 | 504 | 504 |
| 2017 | 786648328 | 505 | 505 |
| 2018 | 848091676 | 505 | 505 |
| 2019 | 903160297 | 504 | 504 |
| 2020 | 964964792 | 504 | 504 |
| 2021 | 1030573330 | 504 | 504 |
| 2022 | 1095558369 | 502 | 502 |
| 2023 | 1160956732 | 502 | 502 |
| 2024 | 1231032496 | 502 | 502 |
| 2025 | 1295035732 | 502 | 502 |

- **Every year passes the count check.** From 2014 on, the page also carries a CIK on every row,
  so ADR-454's one-line-per-issuer rule can be applied directly. For 2011–2013, 60 tickers never
  appear in 2014 or later. Those need a CIK found another way, for example EDGAR company search
  by the row's company name.
- **The size of the price blocker, measured:** 821 distinct tickers appear across the 15 snapshots,
  and **319 of them are not in the 2025 list** (231 distinct CIKs among the 2014+ rows). Some still
  trade after leaving the index. The rest were acquired or delisted, and ADR-454 needs daily
  prices for them up to their last trading day. That is on the order of 200–300 names.
- The snapshot dates lag 30 June by up to 19 days (2023: 06-19, 2025: 06-11). A change between
  the snapshot and the formation date is missed. The data ADR must say whether to fill these from
  the page's own "changes" table or accept them as a stated limit.

**Updated verdict:** route 3 is the membership route to adopt in a data ADR. Prices for
departed names are the one hard blocker that remains.

## CIK map for 2011–2013 (ADR-455 §5), built on 2026-12-10

`cik-map-2011-2013.json` covers the 60 tickers that appear only in the 2011–2013 snapshots.
- 40 were matched by normalised name in SEC's `cik-lookup-data.txt` to a single entity that filed
  10-Ks.
- 10 matched several entities. Each was resolved to the only candidate that filed a 10-K in
  2010–2013, or that has older filing pages.
- 7 had no name match. A candidate was supplied by hand and confirmed by EDGAR's current or
  successor name and filing history (for example, Kraft Foods Inc is now Mondelez, McGraw-Hill
  is now S&P Global, and Washington Post Co is now Graham Holdings).
- **3 are unresolved: El Paso (EP), J. C. Penney (JCP) and JDS Uniphase (JDSU).** Their only
  name matches are non-filing or subsidiary entities. That is at most 3 of about 500 per
  formation (≤ 0.6 %), under ADR-455's 2 % limit. Under ADR-455 they are unscorable unless a
  later session resolves them.

The match used a company-name check and an EDGAR filer check only. No financial field was read.

## 2026 snapshot (terminal formation), pinned on 2026-12-11

ADR-458 rule 6 makes the last pinned calendar formation (2026-06-30) a required snapshot. Under the
ADR-456 cutoff (the last revision at or before the 16:00 New York close, 20:00Z), it is revision
**1361794875** (2026-06-30T03:37:58Z, 218,052 bytes, SHA-256 `a41ed18a…4bd845dd`). The next
revision is 1363301600 (2026-07-09), whose parent is 1361794875, so no revision falls between the
pin and the close. The page has 502 distinct tickers, inside the 490–510 count check, and every
row carries a CIK. It is in `wikipedia-revisions.json` and `membership-2011-2026.json` (renamed
from `membership-2011-2025.json`; the 2011–2025 entries are byte-identical to the old file).

Against 2025 there are 28 tickers added and 28 dropped. Some are renames of the same issuer (for
example BK → BNY and FI → FISV). The rest include the additions announced in July 2025: DDOG for
JNPR, TTD for ANSS, and XYZ for HES. [ASSUMPTION] Those three pairs are checked against this
session's knowledge of S&P announcements, not a re-fetched notice. Membership only: no price or
fundamental was read.

## Symbol-cell and CIK-source audit (ADR-459), 2026-12-11

An outcome-free ops review (QF-ADR454-VENUE-MARKUP-01, -LEGACY-SYMBOL-CIK-01) found rows that
ADR-455 §2's wording dropped. Session #388 reproduced it on the same 16 pinned pages (all
hashes match) by taking an inventory of every data row's symbol cell:

| Pins | Symbol-cell markup | Dropped before ADR-459 |
|---|---|---|
| 2011 | 409 `NyseSymbol`, 91 `NasdaqSymbol` | `BRKb`, `BFb`, `VIAb` (lowercase class letter) |
| 2012–2018 | `NyseSymbol`/`NasdaqSymbol` only | none |
| 2019–2026 | plus one `{{BZX link|CBOE}}` each | CBOE |

CIK sources: from 2014 on, every row has a CIK cell. A numeric link CIK appears on 2–5 rows a
year, and it disagrees with the cell only for EVHC in 2017 (link 0001678531, cell 0000895930).
EDGAR (`data.sec.gov/submissions`, fetched 2026-12-11) gives 0000895930 = AMSURG CORP, whose last
10-K was filed on 2016-02-25, and 0001678531 = Envision Healthcare Corp (formerly New Amethyst
Corp.), whose 10-Ks were filed on 2017-03-01 and 2018-03-01. So 2018's ticker-only link plus the
cell 0000895930 named the predecessor. Both years are now set by dated override. Same-ticker CIK
changes between consecutive years (AGN, GOOGL/GOOG, CB, WBA, JCI, KHC, FTI, LLL, WRK, BG,
NAVI) are real reorganisations and are not treated as conflicts.

The link-only CIKs of 2011–2013 are T (0000732717), BRKb/BRK.B (0001067983), MMI (0001495569),
MPC (0001510295), TRIP (0001526520) and ZION (0000109380). Five match the 2014 snapshot's cell
CIK for the same ticker. MMI is absent from 2014, and EDGAR names 0001495569 Motorola Mobility
Holdings, Inc., the row's company.

Rebuild result (`membership-2011-2026.json`, per-year `diagnostics`): it adds 3 rows in 2011
(500 rows, unresolved still EP/JDSU/JCP at 0.6 %) and CBOE (0001374310, the same CIK as 2018's
Nasdaq row) in each of 2019–2026, and it changes EVHC 2018's CIK. Nothing else changed, and
row order is preserved. The first rebuild stopped on an unexpected diff: editor comments
(`<!-- DO NOT CHANGE THIS TICKER TO BRK-B … -->`) in the 2021–2026 BRK.B/BF.B symbol cells.
Comments do not render, and they are now removed before parsing (ADR-459 decision 1).
Membership only: no price, fundamental or return was read.

## Registrant audit (ADR-466), 2026-12-15

The section above says that the same-ticker CIK changes between years "are real reorganisations".
That is true of the reorganisations, but not of the **years** in which the pages changed the CIK. EDGAR
submissions metadata (form type, filing date and period date only) for all 803 issuers in the table
showed 45 member-years on the wrong registrant:

| Cause | Rows |
|---|---|
| Page kept the dead predecessor | ACT 2014; AGN 2015-17; APA 2022; AVGO 2017-18; CI 2019-20; DIS 2020; ENDP 2015-16; ETN 2013; GGP 2014-17; KHC 2016; LLL 2017-18; MDT 2016-18; MYL 2016-18; WRK 2019-20 |
| Borrowed 2014 CIK had no eligible 10-K yet | ESRX 2011-12; ICE 2011-13; PRGO 2012-13 |
| Row named a successor with no eligible 10-K yet | PRGO 2014 |
| CIK of another company | FOX and FOXA 2019-20; NAVI 2014; NWSA 2011-13; VIAC 2020 |

- **How they were found.** Rows without an eligible 10-K (53 before, 21 after), rows whose registrant
  never files another 10-K although the member continues, and every same-ticker CIK change.
- **Cross-check.** The company name on each of the 16 pinned pages (refetched, all hashes match) was
  compared with the registrant's current and former EDGAR names. It found no further wrong row.
- **Result.** `registrant-audit.json`. The rebuilt table changes those 45 CIKs and nothing else.
- **Limit.** A subsidiary that files under its parent's name in every year would not be found.

## The last three CIKs resolved (session #406, 2026-12-15)

El Paso, J. C. Penney and JDS Uniphase were unresolved because #382 matched current EDGAR names only. Their
former names identify them, and each filed the 10-Ks for its formations:

| Ticker | Years | CIK | EDGAR former name | EDGAR name now |
|---|---|---|---|---|
| EP | 2011 | 0001066107 | EL PASO CORP/DE | EL PASO LLC |
| JCP | 2011-2013 | 0001166126 | J C PENNEY CO INC | Old COPPER Company, Inc. |
| JDSU | 2011-2013 | 0000912093 | JDS UNIPHASE CORP /CA/ | VIAVI SOLUTIONS INC. |

They are recorded in the hand map, as ADR-455 section 5 provides. Every row in all 16 snapshots now has a
CIK. The rebuild changed only these seven rows. ADR-466 and ADR-467 quote counts from before this
change.
