# ADR-454 implementation record

- **Status:** DRAFT. It is not frozen yet. It is frozen, and its SHA-256 pinned beside ADR-454's,
  in the commit that adds the runner, before any real point-in-time data are read.
- **ADR-454 SHA-256 as committed (`ad8d0d5eb`):**
  `8e909eab06e09a6b80cca26438c75e56f1b5c194efcc66c5bd1878d0b713af22`

## Built (synthetic tests only; no real data read)

| ADR-454 § | Code | Tests |
|---|---|---|
| §6 statistic | `cross_sectional/preregistered_active_test.monthly_active_returns`: compounds each leg within a calendar month and drops any month with a missing session | `tests/unit/test_preregistered_active_test.py` |
| §6 test | `hac_one_sided_t`: Bartlett HAC, NW-1994 lag, Student-t(M − 1) | same |
| §6 branch 2 | `stationary_bootstrap_p`: resamples the centred series, studentises with the observed lag, p = (1 + #{t* ≥ t}) / (1 + B) | same |
| §6 calibration | `hac_size_calibration`, `bootstrap_size_calibration`, `null_active_series` (AR(1) φ ∈ {0, 0.2, 0.4}; t(5) scaled to unit variance or GARCH(1,1) α₁ = 0.10, β₁ = 0.85; 100-step burn-in) | same |
| §1, §3 formation | `cross_sectional/preregistered_formation.form_gp_portfolio`: drops financials (SIC 6000–6999), keeps one class per CIK (larger dollar volume, ties to the first symbol alphabetically), takes the latest original 10-K that has five sessions before formation and a fiscal year end no more than 18 months old, scores GP/A, and selects the top quintile through `long_only_weights` over symbols sorted alphabetically | `tests/unit/test_preregistered_formation.py` |
| §4, §6, §7, §9 evaluation | `cross_sectional/preregistered_runner.evaluate_adr454` (in memory): formation dates, both legs at 10 bp, monthly active returns, the 60-month floor, HAC calibration then bootstrap calibration (seed 454) or `NOT_RUN_SIZE`, the p-value, the Bonferroni line, annualised mean, upper bound, TE, IR, active beta/alpha, the three gate conditions, 25/50 bp sensitivity, and the verdict | `tests/unit/test_preregistered_runner.py` |
| §1, §5 account | `cross_sectional/preregistered_account.annual_buy_and_hold_returns`: equal weight at each formation close, drift between formations, delisting return (or 0) on the first missing day, then pro-rata reinvestment charged as a forced sale (2·w one-way turnover), cash if nothing is left | `tests/unit/test_preregistered_account.py` |

## Implementation choices (made before data, binding once frozen)

1. **Bootstrap calibration by the warp-speed method** (Giacomini, Politis & White 2013, *Econometric
   Theory* 29(3)): one bootstrap resample per Monte Carlo replicate, critical value = the 95th
   percentile of all replicates' t*. ADR-454 fixes 10,000 replicates per cell but not the resamples
   inside the calibration. A full double loop (10⁴ × 10⁴ per cell) is not computable here. The
   real-data bootstrap p-value still uses 10,000 resamples, as ADR-454 states.
2. **Calibration seed is 454** for both calibrations, fixed now so a borderline cell cannot be
   decided by choosing a seed afterwards.
3. **Formation-day return** = the old holdings' drift up to that close, minus the rebalancing cost.
   The first formation day's return is −c (from cash, one-way turnover 1).
4. **Delisting** (no look-ahead): a held name whose close is missing earns its delisting return
   (0 if none was supplied) on that day. Its value is reinvested at that same close.
5. **The benchmark is the scorable eligible set.** These are the names the sort ranks, so book
   minus benchmark measures selection only. Members that cannot be scored are counted
   (`n_unscorable`) and reported, but they are not held. ADR-454 says "equal-weight universe",
   and this choice pins that phrase down.
6. **Five-session lag.** At least five sessions must fall strictly after the filing date and
   strictly before the formation session. The formation session itself does not count.
7. **"Latest" 10-K** means the latest filing date, with ties broken by the later fiscal year end.
   An 18-month-old fiscal year end is still eligible (the cutoff is inclusive).
8. **Window ends at the last formation date.** That formation is not traded. Daily series start at
   the first formation close, so its partial month (June) is dropped by the §6 rule.
9. **Upper bound** = 12 × (mean + c·SE), where c is the t(M − 1) 95 % quantile on the HAC branch
   and the 95 % quantile of t* on the bootstrap branch (10,000 resamples, seed 454).
10. **Gate holdout tail** = `split_panel_holdout` applied to the book's daily index (last
    max(20 %, 252) sessions). Sharpe values use `backtesting.metrics.sharpe_ratio`.
11. **Active beta and alpha** come from an OLS fit of monthly a_m on the EW leg's monthly return.
    They are descriptive only.

12. **Filing source parser (`cross_sectional/fsds_filings.py`).** It reads SEC Financial Statement
    Data Sets quarters. It keeps form `10-K` only, and drops `10-K/A` and `10-KT`. It keeps parent
    entity rows only: an empty `coreg`, and no `segments` value where that column exists. It
    keeps USD values whose `ddate` equals the submission's `period`. For flows it requires
    `qtrs = 4`; for `Assets` it requires `qtrs = 0`. ADR-454's "Revenues" and "CostOfRevenue"
    are read as concepts through the project's existing ordered tag fallbacks
    (`app/data/fundamentals.py`: revenue, COGS, GrossProfit, Assets). The first tag present wins.
    If one tag has two different values in the same context, the field is left missing rather
    than choosing between them. Only rows whose `version` is a standard `us-gaap/<year>`
    taxonomy are read. A filer extension reuses the local name with the accession as `version`,
    and before this rule it could be admitted, or could blank a valid standard value as a
    false conflict (ops review QF-ADR454-FSDS-TAXONOMY-01). `ifrs/*` rows are also dropped. In
    the four measured quarters, 16 of 228,373 10-K rows for the pinned tags were non-standard (all
    in 2021q2), so the coverage table below is unchanged to within those rows.

13. **Member builder (`cross_sectional/snapshot_members.py`).** The checks run in a fixed order:
    the CIK (the row's own, else the 2011–13 map), then the SIC code (from FSDS `sub.txt` by
    CIK), then a formation-date dollar volume, which also proves the name traded at the
    formation close. A row that fails a check is dropped and listed under the first check it
    fails. The dollar volume must be finite and positive; a NaN, infinite, zero or negative
    value counts as unpriced, exactly like a missing one. ADR-455's two limits are read
    separately, each against the original snapshot row count: `unresolved_share` (§5) and
    `unpriced_share` (§4), with `breaches_input_limit` true when either is strictly above 2 %
    (10 of 500 passes, 11 of 500 stops). An unknown SIC is dropped rather than assumed
    non-financial. It is reported on its own (`unknown_sic_share`, with a reason per row:
    `no_record`, `lag_only` or `conflict`), never added into either limit; since ADR-458 it has
    its own 2 % limit (choice 19). (An earlier `dropped_share` summed all three; ops review
    QF-ADR455-FORMATION-QUOTE-01 / CLOSE-BOUNDARY-01.) The price adapter that supplies the
    volume must take it from the formation-date bar itself and never substitute an earlier bar.

14. **Delistings need dated evidence (`preregistered_account.TerminalEvent`).** A held name's
    missing close counts as a delisting only if the input supplies a `TerminalEvent` for it
    whose `last_close` is the name's last price date. Any other missing close (an intermittent
    gap, an unexplained truncation, or an event dated on another day) raises, and the
    evaluator maps that to `NOT_RUN_INPUT`. A price after a name's terminal event also raises.
    An event without a vendor delisting return keeps ADR-454's last-close fallback, and the
    evaluator lists those names in `last_close_fallbacks` (the "flagged" in ADR-454's delisting
    rule). The terminal-event source must be issuer-matched (CIK) and dated independently of
    the price file, and the price adapter must state its adjustment basis so that an
    acquisition's consideration is not counted both in adjusted prices and as a delisting
    return (ops review QF-ADR454-DATED-TERMINAL-01).

15. **Terminal-event source (`cross_sectional/edgar_delisting.py`).** A held name's missing
    close becomes a `TerminalEvent` (with no vendor return, so it is flagged) only if EDGAR's
    keyless submissions file for the member's CIK lists a Form `25` or `25-NSE` filed from 30
    days before to 7 days after the name's last price date, both ends inclusive. Amendments are
    ignored. Only the submissions file's `recent` block is read. A notice that sits only in an
    older page is missed, and the missing close then fails closed (`NOT_RUN_INPUT`). The window
    was set from metadata only, before any price was read: for 80 departed members, Tiingo's
    listing end date was compared with their notice dates. Exchange 25-NSE notices fall 0 to 5
    days after the end date, issuer Form 25s fall about 6 to 15 days before it, and one notice
    fell 227 days before. The window keeps the first two groups and excludes the stale one.
    On real data the parser ran without error on 255 departed issuers, and 199 of them have at
    least one notice. Issuers with none are mostly names that left the index but kept trading,
    and those have no missing close to explain.

16. **Membership table (`cross_sectional/wikipedia_membership.py`,
    `membership-2011-2026.json`).** `read_pinned` refuses a page whose SHA-256 differs from its
    pin, then parses it exactly as ADR-455 §2 says: the component section only, the two symbol
    templates only, and 490 to 510 distinct tickers. `resolve_ciks` applies §5 as written. It
    takes the row's own CIK first. Otherwise it takes the 2014 snapshot's CIK for the same
    ticker, but only if the two company names agree once case and punctuation are removed.
    Otherwise it uses the hand map, and failing that the row is unresolved. Session #382's map
    had used a looser rule: only tickers absent from every 2014+ snapshot were looked up. That
    would have let 23 tickers in 2011–13 rows borrow a later CIK without a name check. Session
    #383 resolved all 23 by EDGAR 10-K filings (`cik-map-2011-2013.json` records why for each).
    Four would have been wrong under the loose rule. GAS in 2011 is NICOR, not AGL Resources.
    CEG in 2011 is Constellation Energy Group, not the 2022 spin-off. DELL in 2011 is Dell Inc.,
    not Dell Technologies. ETN in 2011 is Eaton Corp; Eaton plc did not exist yet. The committed
    table is rebuilt by `build_membership.py` from the 15 pinned pages. Unresolved CIKs are 3 in
    2011 (0.6 %), 2 in 2012 and 2013, and none from 2014 on. All are within ADR-455 §5's 2 %.

17. **Input assembly (`cross_sectional/adr454_inputs.py`).** `build_adr454_inputs` turns the
    membership table, filings, SIC by CIK, daily adjusted closes and share volumes, and EDGAR
    notices into `Adr454Inputs`. Each formation reads the snapshot of its own calendar year.
    Every security is keyed `<CIK>:<snapshot ticker>`, because a bare ticker can name two
    issuers in one window (GAS was NICOR in 2011 and AGL Resources from 2012). The price input
    must therefore carry each security's whole history under that key, following any later
    rename. A member's SIC is the `sic` on its latest FSDS submission (any form) that meets the
    five-session lag (`fsds_filings.sic_as_of`, ADR-458; choice 19), so it is point-in-time, not
    today's code. A counts-only check on the 2021 formation found a SIC for 498 of 499 member CIKs from
    four FSDS quarters. Formation dollar volume, which picks one share class per issuer, is the
    raw (as-traded) close × raw share volume on the formation date itself. It is not computed from
    the adjusted closes, which are kept for returns only. A later split or dividend rescales
    adjusted closes. Ranking on them would pick the wrong class: raw 100 × 100 against 70 × 100
    picks A, but with A adjusted to 50 (a later split) or 60 (dividends) the adjusted product picks B
    (ops review QF-ADR454-TIINGO-TURNOVER-01). The raw close, the volume and the adjusted close must
    each be finite and positive on that session, checked before multiplying, so two negative
    operands cannot make a positive turnover. A row failing any of these is unpriced against the
    original snapshot denominator, and nothing is forward-filled. The three panels must share one
    session index and one column set. A breach of
    either ADR-455 limit, or a year with no snapshot, raises, and the run records
    `NOT_RUN_INPUT`. A series that ends before the window does gets a `TerminalEvent` only if
    choice 15 finds a notice. Otherwise there is no event, and the account fails closed.
    `DataQualityEngine` (ADR-454 input requirement 4) is run by the run-once script on the price
    input before assembly; it is not part of this function.

18. **Exchange-calendar preflight (`cross_sectional/adr454_calendar.py`; ops review
    QF-ADR454-CALENDAR-PREFLIGHT-01).** The session grid is an independent input,
    `SessionCalendar(sessions, start, end, source_sha256)`, with declared inclusive bounds. It is
    never derived from a price file. `load_session_calendar` reads an ASCII/LF `session_date`
    file only if its SHA-256 matches the pinned value. The calendar must be non-empty,
    timezone-naive civil dates, strictly increasing and inside its bounds. A formation exists for
    year Y only if the declared end reaches 30 June Y, so a truncated calendar cannot promote an
    earlier June session to a formation date. The price panel must carry exactly the calendar's
    sessions between the first and last formation: an absent whole row, a duplicate, an
    out-of-order date, or a date that is not a calendar session is refused before any accounting
    (`NOT_RUN_INPUT`). Without this, a missing 30 April row turned 100 → 110 → 121 into a +21 % 1
    May return and silently dropped April. A missing cell with dated terminal evidence is still
    handled by choice 14. The retained months are fixed from the calendar alone: whole months
    inside the declared bounds whose every session lies between the first and last formation
    (the partial first formation month drops, as §6 says). `evaluate_adr454` then runs, in this
    order: calendar checks, formations and membership, panel dates, the 60-month gate, the
    HAC calibration, the bootstrap calibration if needed, and only then the observed account and
    statistics. After the account, the monthly index must equal the preflight months exactly or
    the run is `NOT_RUN_INPUT`. Synthetic tests prove that the short, malformed-calendar,
    absent-row and dual-size-failure cases make no observed accounting or statistic call.
    The run's calendar is pinned by ADR-457: `calendar/xnys-sessions-2011-06-01_2026-06-30.csv`
    (3,792 XNYS labels, SHA-256 4171b19f…2b6b198a5), loaded only via
    `adr454_calendar.load_pinned_calendar`. An independent rule-based rebuild
    (`calendar/xnys_rules.py`) matches it label for label. Calendar labels do not prove that a
    session's bar exists, and they carry no close times. Roster effective-date provenance is
    covered by ADR-455/456, not by this check.

19. **SIC timing and the terminal formation (ADR-458; ops reviews QF-ADR454-SIC-CUTOFF-01,
    SIC-METADATA-01, TERMINAL-ROSTER-01).** `fsds_filings.sic_as_of(records, formation,
    sessions)` admits a SIC record only when at least five pinned sessions fall strictly between
    its filing date and the formation (`preregistered_formation.lag_satisfied`, the same test as
    the score's choice 6). No acceptance, header or close time is read, so a row filed on the
    formation day is inadmissible before or after the close, in EDT or EST, on a full or early
    close. Among admissible rows the latest filing date wins. One distinct code there collapses;
    two or more are a `conflict` (unknown, no fallback, never by order or accession). An
    accession seen twice with a different CIK, date or SIC refuses the input. A CIK with records
    only inside the lag is `lag_only`. `build_adr454_inputs` takes the `SicRecord` list and
    applies this with the pinned calendar itself. Unknown SIC above 2 % of snapshot rows at any
    formation refuses (`SnapshotMembers.breaches_input_limit`). The reviewer's witness (3571 at
    15:30 and 6021 at 16:40, both filed on the 2025-06-30 formation) now gives the predecessor's
    code in every input order, or `lag_only` without one. The last calendar formation
    (2026-06-30 under ADR-457) is admitted like the others: `evaluate_adr454` requires its
    membership (`NOT_RUN_INPUT` otherwise), and the assembler applies its SIC and price limits.
    It is never traded: `_legs` forms no portfolio there, and changing its roster changes neither
    leg. Holdings are marked to its close with no cost. The 2026 roster is pinned (revision
    1361794875; `source-audit-membership.md`).

20. **Symbol-cell parsing, CIK sources and dated overrides (ADR-459; ops reviews
    QF-ADR454-VENUE-MARKUP-01, QF-ADR454-LEGACY-SYMBOL-CIK-01).** `parse_snapshot` splits the
    table on whole separator lines, skips header rows, removes wikitext comments, and reads the
    ticker from the symbol cell only (`NyseSymbol`, `NasdaqSymbol`, `BZX link`). Unknown markup
    or a token outside `[A-Z][A-Z0-9.-]*` becomes an `UNPARSED:` row with a `problem`, which
    counts as unresolved under ADR-455 §5. It is never dropped and never uppercased. The link
    CIK and the cell CIK are both kept, and a disagreement is a `cik conflict` (unresolved).
    `apply_overrides` maps a raw token to a ticker and CIK only for the named year's pinned
    revision, and only if exactly one row matches (`membership-overrides.json`). `resolve_ciks`
    never fills a problem row from the 2014 snapshot or the hand map. The rebuilt table adds
    BRK.B, BF.B and VIA.B in 2011 and CBOE in 2019–2026, and moves EVHC 2018 from AmSurg
    (0000895930) to Envision (0001678531). Each year also lists diagnostics. Nothing else
    changed (`source-audit-membership.md`).

21. **Reviewed terminal notices (ADR-460; ops review QF-ADR454-TRANSFER-CONTINUITY-01).**
    Supersedes choice 15's "a notice in the window makes a terminal event". A Form 25 removes a
    class from one exchange and can be a venue transfer (Viacom class B, NYSE → Nasdaq,
    2011-12-01; Cboe, Nasdaq → Cboe BZX, 2018) or concern a sibling class. Every in-window
    notice of a security whose series ends early needs a `NoticeReview` keyed by (accession,
    `<CIK>:<ticker>`): `terminal` (last trading day), `transfer` (successor listing, first
    successor session) or `other_class`, each with at least one evidence reference. Only a
    `terminal` review whose last trading day equals the series' last close makes a terminal
    event. An unreviewed notice, a date mismatch, or a terminal plus a transfer review refuses
    (`NOT_RUN_INPUT`). A transfer or other-class review makes no event, so a missing successor
    bar stays an unexplained missing close, which the account refuses: no forced sale, no
    synthetic price. `build_adr454_inputs` takes a required `notice_reviews`. The review table
    is not built yet; it comes from filing documents, before any price is read.

22. **Registrant CIKs (ADR-466).** A row's CIK is the registrant that filed the latest eligible 10-K
    of the listed issuer, or of the index member it succeeded if it has none yet. 45 member-years
    named a dead predecessor, a successor that had not filed, or another company. They are dated
    overrides now. `audit_registrants.py` recomputes the check from EDGAR form types and dates;
    its output is `registrant-audit.json`. 21 member-years still have no eligible 10-K: 16 new
    issuers, and 5 rows for two banks that do not file with the SEC. They are unscorable.

23. **Share-class keys (ADR-467).** Replaces the `<CIK>:<snapshot ticker>` key of choices 17 and 21.
    Each share class has one key for the whole window, from `adr454_classes.class_keys` and the
    evidenced links in `class-links.json`. The old key booked 88 false sales and repurchases
    in 7,238 year-to-year continuations, and gave `GOOG` and `UA` one key for two classes. The
    score and SIC still use each year's own CIK. Delisting notices are looked up under every
    CIK the class has had. A price column for an unknown key is refused.

## Coverage measurement on real filings (counts only, 2026-12-10)

FSDS quarters 2020q3–2021q2 were parsed. The zip SHA-256 prefixes are 6a402070d4b1f12d,
7cabec2c9b905119, 6a776a9fa3d97447 and 528b91432896eba7. Each formation input was then joined to
the 2021 route-3 members by CIK. No GP value was ranked, compared or printed.

| 2021 formation | Count |
|---|---|
| Members | 504 |
| Non-financial (SIC from `sub.txt`) | 410 |
| Eligible 10-K found | 407 |
| **Scorable (GrossProfit, or revenue and COGS tags)** | **288 (70 % of non-financials)** |
| Unscorable: no GrossProfit and no revenue/COGS pair | 119 |

**What this means, stated before any outcome:** as-filed XBRL tags leave about 30 % of
non-financial members unscorable. They are mostly firms that do not report a cost-of-goods line,
which is a sector-concentrated group. Compustat, the paper's source, imputes COGS for nearly all
firms. Under ADR-454 as frozen (§1 "otherwise unscorable") and choice 5, the test therefore
covers **GP among firms that report gross profit or COGS**, a narrower universe than the paper's.
Each quintile still holds about 58 names. Widening the tag set would be a definitional change,
and it would need its own ADR before any outcome is seen. This record does not make that change.
It is listed as a stated limit.

The real data also exposed a parser bug: FSDS `num.txt` contains rows whose value field is empty.
The parser now skips them, with a regression test.

## Synthetic preview (not the binding calibration; seed 454, 10,000 replicates per cell)

Run on 2026-12-10 to learn, before any data exist, which §6 branch is likely. The binding run
repeats this at the realised M.

| M | test | φ=0 t5 | φ=0 garch | φ=0.2 t5 | φ=0.2 garch | φ=0.4 t5 | φ=0.4 garch |
|---|---|---|---|---|---|---|---|
| 60 | HAC t | 0.060 | 0.063 | 0.070 | 0.069 | 0.090 | 0.090 |
| 60 | bootstrap | 0.060 | 0.064 | 0.067 | 0.062 | 0.069 | 0.064 |
| 168 | HAC t | 0.055 | 0.057 | 0.062 | 0.062 | 0.078 | 0.077 |
| 168 | bootstrap | 0.053 | 0.052 | 0.055 | 0.056 | 0.059 | 0.057 |

What this means, stated before any data exist:
- The HAC t fails the ≤ 0.06 rule at both lengths (φ = 0.4), so branch 1 is unlikely.
- At M = 168 the bootstrap passes, but only narrowly (0.059 against 0.06; the Monte Carlo SE is
  about 0.0024). At M = 60 it fails. **A window much shorter than about 14 years is therefore
  likely to end `NOT_RUN_SIZE`.** That is the rule working as written, not a defect to fix later.

## Still to build (blocked on the point-in-time input)

- A price adapter for members that writes each security's adjusted closes, raw closes and
  raw volumes under
  its share-class key (choice 23). It is blocked: no compatible free departed-name price
  source has been verified (`source-audit-departed-prices.md`). Membership (choice 16), filings
  (choice 12), members (choice 13), terminal-event matching (choices 15 and 21) and assembly
  (choice 17) are done.

- The reviewed notice table (choice 21, ADR-460): one row per in-window Form 25/25-NSE and
  departed security, classified from the filing and issuer documents. It can be built without
  reading any price (the last trading day comes from issuer documents), but it is useful only
  once a departed-name price source exists.

- The script around `evaluate_adr454`. It checks both SHA-256s and calls the function with
  default arguments only (overrides exist for tests). It writes its result exclusively and runs
  once.

A synthetic 7-year panel (M = 84) ends `NOT_RUN_SIZE` in the unit tests. The preview above
predicts exactly that, and it is intended behaviour.
