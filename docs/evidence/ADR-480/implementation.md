# ADR-480 implementation record

- **Status:** DRAFT. ADR-480 is Proposed, not frozen. This record is frozen with ADR-480 in the
  freeze commit, before any gross-profitability input is read. Nothing has been run on real data.

## Built (synthetic tests only)

| ADR-480 § | Code | Tests |
|---|---|---|
| §2.1, §2.2, §2.5, §2.6 | `cross_sectional/adr480_inputs.total_return_panel` turns ADR-479 steps into a monthly total-return index per class (1.0 at the first mark), `TerminalEvent`s, carried member-month counts by June-year, and the list of last-mark fallbacks. ADR-454's account (`preregistered_account.annual_buy_and_hold_returns`) then reads the panel unchanged | `tests/unit/test_adr480_inputs.py` |
| §2.6, §2.8, §3 | `cross_sectional/adr480_runner.evaluate_adr480`: ADR-454's calendar preflight, length floor, Bonferroni line, TE, IR, beta and alpha, gate conditions and verdicts, on the monthly legs, with the test of §2.12. The first formation's own month is dropped, a carried share above 2 % in either leg refuses, and Sharpe is reported at √12. `preregistered_runner` is not changed | `tests/unit/test_adr480_runner.py` |
| §2.12, §2.13 | `cross_sectional/fixed_b_test`: the lag, the simulated reference (its `p` and `critical` agree exactly, by a property test), the size calibration, and `UndefinedTestError` for a series without variation. The receipt adds `size_calibration`, `test_lag`, `critical_value`, `t_statistic` and `active_skewness`; ADR-454's `hac_calibration` and `bootstrap_calibration` stay empty. ADR-454's own test module is not changed | `tests/unit/test_fixed_b_test.py`, `tests/unit/test_adr480_runner.py` |
| §2.6 | `adr480_inputs.carried_shares`: carried over held member-months, per leg and June-year | same |
| §1, §2.3, §2.4 | `cross_sectional/adr480_assembly.build_adr480_inputs`: ADR-454's membership, ADR-467 class keys and ADR-458 SIC per formation; each class's admitting June families as its `dollar_volume`; ADR-479 steps into `total_return_panel` on the calendar's sessions, with ADR-478's pending acquisitions; ADR-455's input limits | `tests/unit/test_adr480_assembly.py` |
| §1, §2 inputs | `cross_sectional/adr480_tables`: `read_steps` (ADR-479 CSVs, chain-checked), `read_june_families` (ADR-474 marks), `read_acquired` (ADR-478 pending kind `acquired`), `read_membership` (ADR-455 table). No fundamentals are read. On the committed tables: 780 classes with 89,200 steps (4 without a return); 8,205 admitted June marks; 3 acquired pending classes. The 25 classes with one mark and no step all have only a 2026-06 mark, the final formation, which is never held | `tests/unit/test_adr480_tables.py` |
| §2.10 | `cross_sectional/adr480_once.run_once`: checks the SHA-256 of the 19 pinned paths (`PINNED`: ADR-454 membership, class links and XNYS calendar, ADR-474 to ADR-479 tables, and `fsds-manifest.json`) and of private anonymous copies of every FSDS quarter that manifest lists before parsing anything (ADR-481). It then claims the result file exclusively and writes a synced `claimed` receipt holding the pins and the calendar's identity (session count, first and last date, SHA-256 of the session list). It parses the FSDS filings and SIC from those same verified handles (choice 12) and records an assembly failure as `NOT_RUN_INPUT`. The receipt is replaced atomically with `complete` and the result, or with `interrupted` and the error after any other failure. A `claimed` or `interrupted` receipt means the one attempt is spent and its reads are unknown: it is never retried, automatically or by hand (Dot, QF-ADR474-PRICE-QA-01) | `tests/unit/test_adr480_once.py` |
| §5 | The sentinels on the committed tables, by placement only (no return value is asserted or printed): Nicor and AGL are two classes and Nicor ends in 2011-12; Forest keeps its June 2014 price and its value arrives in July; Coca-Cola Enterprises falls back; Coventry's value arrives in May 2013; QEP and Yahoo have no ending, so holding either refuses | `tests/unit/test_adr480_sentinels.py` |

## Implementation choices (made before data; binding once frozen)

1. **Reuse ADR-454's account.** The account already holds equal weight from each formation, lets
   weights drift, charges formation and forced-sale turnover, books a terminal event's return in the
   month it falls due and reinvests that month, and refuses any other missing price. Only its input is
   new.
2. **Gaps.** The months a gap step spans are held flat at the previous level, and the step's whole
   return is booked in its `by` month. Each carried month is counted under the June-year it falls in
   (July 2012 to June 2013 is 2013).
3. **Ending inside the year** (§2.5(a)). The class is carried flat to the month before its valuation
   month. A `TerminalEvent` dated there carries the ending step's return, so the value arrives, and is
   reinvested, in the valuation month.
4. **Fallback** (§2.5(b)). The ending is unpriced, or valued after the June that ends the year of the
   month after the last mark. The last mark is kept, and a `TerminalEvent` there has no return, so
   ADR-454's account books zero in the next month and reinvests at that month's close, charging the
   forced sale. That month is counted as carried (choice 8). Nothing at or before the last mark depends
   on the ending, so two worlds that agree up to a June formation form the same targets (Dot's
   paired-world rule; `test_june_targets_do_not_depend_on_a_later_fallback`). An earlier draft sold
   the class at its last mark instead: for a June last mark that left proceeds in cash for July
   (FINDING-389), and the later attempt to drop it from that June's targets used the later ending,
   which Dot rejected as look-ahead.
   A class that ADR-478 lists as pending with kind `acquired` (Andeavor, Broadcom, El Paso) has no
   ending step, but it falls back in the same way (`pending_acquisitions`).
5. **No ending** (§2.5(c)). No event is made. If the class is held, its missing price makes the
   account refuse (`NOT_RUN_INPUT`). A gap that spans the closing June of a lot's year puts a carried
   price there, which the account would read as a mark and sell the old lot at (Codex FINDING-390).
   So before the account runs, `_require_closing_marks` refuses when any lot of either leg, including
   a benchmark-only name and the final cutoff, is still held at its closing June and that price is
   carried (`Panel.carried_marks`). A lot disposed of by a terminal event before the close is not
   held there. Synthetic tests run the full evaluator: book, benchmark-only and final-cutoff cases
   refuse; a gap that ends on an observed June and an unheld class do not.
6. **A non-ending step without a return** refuses at once (§2.7).
7. **Dates.** Each month is dated at its last XNYS session, from the ADR-457 calendar. ADR-454's June
   formation close is the last session on or before 30 June, and the account requires the formation
   date in the price index. A month with no session refuses.
8. **Carried share** (`carried_shares`, §2.6), for one leg and the year after each formation:
   - numerator: carried months of the leg's names in that June-year;
   - denominator: the months after the formation, through the next one, in which each name has a
     price, plus one for each terminal event that falls due in the year.
   - a fallback's zero month is in both: carried, and held as the month its event falls due.

   The 2 % test is applied to each leg separately.
9. **Share-class choice** (§2.3). `form_gp_portfolio` keeps the class with the strictly larger
   `dollar_volume` among the names sorted by symbol, so the first symbol wins a tie. ADR-480 passes the
   number of fund families in ADR-474's `families` field for the class's June mark as that value. The
   formation code is unchanged.
10. *(choice)* **Gate Sharpes.** `metrics.sharpe_ratio` annualises by √252. The monthly values are
    scaled by √(12/252) for reporting. The gate conditions compare signs and orderings, so the scale
    does not change them.
11. **Unmarked sibling** (§2.3). After `members_from_snapshot`, a row without an admitted June mark is
    removed from `unpriced` when another class of the same CIK is a member at that formation. The
    denominator stays the original snapshot row count.
12. **Carried June** (§2.4). A June price that a gap carries flat is in the panel, but it has no
    admitted mark, so the member is unpriced and never bought at it
    (`test_build_adr480_inputs_never_buys_at_a_carried_june_price`).
13. **Order of the test steps** (§2.12). `adr480_runner.decide_size` takes only the calendar. It makes
    the calendar and length checks, simulates the reference and runs the size check. `run_once` calls
    it after the claim and before any financial reader, then writes `size_check` into the `claimed`
    receipt. A refusal is recorded as `complete` with zero reader calls. A pass hands the same
    `SizeDecision` to `evaluate_adr480`, which refuses a decision made for another calendar and does
    not repeat the check. A later `NOT_RUN_INPUT` keeps the sizes. An earlier draft made this decision
    after parsing, so an input failure could hide it (FINDING-404). `UNDEFINED_TEST` comes after the accounts, because only they can show it.

## Pre-freeze structural checks (prices and membership only; no fundamental read)

On 2026-12-18 `build_adr480_inputs` ran on the committed tables with the pinned XNYS calendar, every
CIK given a stub SIC and no filings. No GP value, rank, portfolio or return was computed. All ADR-479
class keys map to ADR-467 keys. Unpriced members per formation (§2.4, against the snapshot rows):
0 in every June except 2015 (2 of 502, 0.40 %: TEG, QEP) and 2020 (1 of 505, 0.20 %: TMUS), all under
ADR-455's 2 % limit. The panel has 134 terminal events, of which 8 are fallbacks. A separate census of
the full membership gave carried shares of 0.30–0.82 % per June-year, and 1.69 % in 2023. 2023's
excess comes from single missing marks in 2022-07 and 2022-11. Dreyfus filed only NT NPORT-P notices
for 2022-07-31. Shelton's "2022-11-30" N-PORT-P filings carry September prices and fail ADR-474's
agreement rule. QEP (2015) and Yahoo (2017) would refuse under §2.5(c) if held, and so would the three
banks (2023) under §2.5(d).

A closing-mark census (2026-12-18, same inputs): of all members with an admitted June mark, one has a
gap spanning the next June, QEP 2014→2015 (gap 2015-05 to 2015-07). Under Armour class C has no
June 2017 mark, so it is never bought before its 2018 gap.

With the pinned FSDS `sub.txt` SIC (no `num.txt` read, so still no financial figure), ADR-458's
unknown-SIC share per formation is 0.60 % in 2011 (CFN, MMI, QEP: `lag_only`), 0.20 % in 2018
(EVRG, `lag_only`), 0.20 % in 2019–2021 and 0.40 % in 2022 (First Republic, then also Signature:
`no_record`, as ADR-466 expects for bank-regulator filers), 0.40 % in 2026 (two new 2026 registrants),
and 0 otherwise. No formation breaches the 2 % limit. This assembly takes about 15 minutes, mostly in
`sic_as_of`.

## §2.5(c) classes: what the corpus holds (2026-12-18)

- **QEP, 2015-06.** ADR-474 has one family: Vanguard, five rows at 18.5099–18.5185. Dot's
  out-of-corpus lead, an Event Driven and Distressed Strategies Fund N-Q (60 shares, $1,111; implied
  $18.5167 ± 0.0083), agrees within its rounding band. It is not an approved family, so the mark
  stays `single_family` under the present rule.
- **Yahoo/Altaba, 2017-06.** No corpus family holds the class in June 2017 under either name. Its
  marks end in May; it left the index in mid-June and was renamed Altaba on June 19. The only same-date
  figure is the issuer's own N-CSR market value of $54.48, which is documentary, not a fund holding.

Neither mark is admitted. That does not bind, because a presence check on the pinned FSDS (booleans
only, no value printed) shows neither class is scorable where it would be held. Under the pinned parser, QEP's
FY2013 10-K (filed 2014-02-25) and Yahoo's FY2015 10-K (filed 2016-02-29) yield no admissible
gross-profit tag and no admissible aggregate revenue and cost-of-revenue pair, so
`gross_profitability_of` returns None. Both are outside the 2014 and 2016 benchmark and book. Both
issuers do report cost lines, but disaggregated (Yahoo: traffic acquisition and other costs; QEP:
expense categories such as purchased commodities). The parser does not recombine them and no
issuer-specific change is made. This is the selection limit ADR-454's coverage measurement already
states. §2.5(c) stays as a sentinel.

**Pre-freeze exposure log.** Two eligibility bits (QEP 2014 and Yahoo 2016 unscorable) were
observed before the freeze, on 2026-12-18, by field presence only. No GP value, rank or portfolio
was computed. This is recorded separately from outcome blindness (Dot, QF-ADR474-PRICE-QA-01).

## Later-corroboration exposure (2026-12-18; prices and membership only)

Every admitted June mark rests on fund reports accepted after June 30 (about 60 days later), so
admission and class choice use later information (ADR-480 §2.4 "Estimand scope"). Counted with
`uv run python ../docs/evidence/ADR-480/later_corroboration.py ..` from `backend/` on the committed
membership, class links and ADR-474 marks, formations 2011–2025: 7,500 issuer-formations
screened, 7,497 with an admitted class. No return, rank, fundamental or filing acceptance
timestamp is read, so this is not a per-mark latency census.

- June marks: 295 with two families, 4,485 with three, 3,425 with four. None with one (unadmitted).
- Excluded, no admitted June mark: 3 (2015 TEG, QEP; 2020 TMUS).
- Sibling kept because the other class has none: 2 (Under Armour 2017, 2018).
- Family count picks the class: 9 (GOOG 2014–15, DISCA 2015–18, NWS 2016–18). In every one, the
  alphabetical ADR-467 tie-break picks the same class, so on these tables the count never changes
  the class choice. This is not a claim about what a rule using only June-available information
  would have chosen. Ties decided alphabetically: 33.
- Kept class resting on exactly two families: 187 of the 7,497 (19–22 a year 2011–2019, 0 in 2020–2021 and
  2023–2025, 1 in 2022). One fewer later report would have excluded each of them.

## FSDS input (pinned, not read)

`fetch_fsds.py` downloads the SEC Financial Statement Data Sets quarters 2009q1–2026q2 to a store
outside the repository (about 4 GB) and writes `fsds-manifest.json`: each quarter's URL, size and
SHA-256. It opens no zip, so no GP value has been read. `run_once` copies every listed zip to a
private anonymous temporary file, hashes the copied
bytes against its pin, and parses the same retained handle after claiming (ADR-481). A staging path
replacement or in-place write after verification cannot substitute parser bytes. Every handle closes
on every exit. The receipt adds ordered quarter/hash identities under `fsds_snapshots`, bound to the
manifest by its existing pin. The current corpus would require about 5.64 GB additional transient disk;
copy/hash failure before claim spends no attempt. These are synthetic-tested custody mechanics, not
source acceptance or a real snapshot capture. The owner/reviewer still must designate the execution
account/host and canonical receipt before a separately accepted freeze/run.

2009q1 starts the window because the first 10-K XBRL filings date
from mid-2009, and the 18-month fiscal-year limit reaches back from the 2011 formation.
Retrieved 2026-12-18: 70 quarters, 5.64 GB. 2009q1 holds header-only tables (no XBRL 10-K yet).
2020q3–2021q2 match the SHA-256 prefixes in ADR-454's coverage measurement of 2026-12-10.
The SEC reprocessed the historical FSDS extraction in December 2024. These pins certify the snapshot
retrieved here, not the content of the data sets as first published.

## Still to build before the freeze

- The outside reviewer's decision on the 2026-12-23 amendment (§2.8, §2.12, §2.13).
- The freeze commit, after the outside reviews: `docs/evidence/ADR-480/pins.json` holding
  `adr480_sha256` (this ADR's bytes), `building_commit` (the 40-hex commit that built the inputs,
  §2.10) and `pins` (one SHA-256 per `adr480_once.PINNED` path), and ADR-454 recorded as
  `NOT_RUN_INPUT`. The launcher is built: `scripts/adr480_run.py <accepted freeze commit>` calls
  `adr480_once.launch`, which refuses without `pins.json`, when the ADR's bytes differ from it, or
  when `verify_checkout` or `verify_environment` (installed packages vs `uv.lock`) fails (§2.10 provenance; one synthetic git-repository test per refusal,
  each shown live by removing its check), loads the pinned XNYS calendar, and runs `run_once` with the FSDS store
  `~/.quantforge-fsds`. Its receipt is `~/.quantforge-adr480/result.json`.
