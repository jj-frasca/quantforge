# ADR-480 implementation record

- **Status:** DRAFT. ADR-480 is Proposed, not frozen. This record is frozen with ADR-480 in the
  freeze commit, before any gross-profitability input is read. Nothing has been run on real data.

## Built (synthetic tests only)

| ADR-480 § | Code | Tests |
|---|---|---|
| §2.1, §2.2, §2.5, §2.6 | `cross_sectional/adr480_inputs.total_return_panel` turns ADR-479 steps into a monthly total-return index per class (1.0 at the first mark), `TerminalEvent`s, carried member-month counts by June-year, and the list of last-mark fallbacks. ADR-454's account (`preregistered_account.annual_buy_and_hold_returns`) then reads the panel unchanged | `tests/unit/test_adr480_inputs.py` |
| §2.6, §2.8, §3 | `cross_sectional/adr480_runner.evaluate_adr480`: ADR-454's calendar preflight, length floor, size calibration (seed 454) and branches, HAC or bootstrap p-value, Bonferroni line, upper bound, TE, IR, beta and alpha, gate conditions and verdicts, on the monthly legs. The first formation's own month is dropped, a carried share above 2 % in either leg refuses, and Sharpe is reported at √12. `preregistered_runner` is not changed | `tests/unit/test_adr480_runner.py` |
| §2.6 | `adr480_inputs.carried_shares`: carried over held member-months, per leg and June-year | same |
| §1, §2.3, §2.4 | `cross_sectional/adr480_assembly.build_adr480_inputs`: ADR-454's membership, ADR-467 class keys and ADR-458 SIC per formation; each class's admitting June families as its `dollar_volume`; ADR-479 steps into `total_return_panel` on the calendar's sessions, with ADR-478's pending acquisitions; ADR-455's input limits | `tests/unit/test_adr480_assembly.py` |
| §1, §2 inputs | `cross_sectional/adr480_tables`: `read_steps` (ADR-479 CSVs, chain-checked), `read_june_families` (ADR-474 marks), `read_acquired` (ADR-478 pending kind `acquired`), `read_membership` (ADR-455 table). No fundamentals are read. On the committed tables: 780 classes with 89,200 steps (4 without a return); 8,205 admitted June marks; 3 acquired pending classes. The 25 classes with one mark and no step all have only a 2026-06 mark, the final formation, which is never held | `tests/unit/test_adr480_tables.py` |
| §2.10 | `cross_sectional/adr480_once.run_once`: checks the SHA-256 of the 17 pinned paths (`PINNED`: ADR-454 membership and class links, ADR-474 to ADR-479 tables) before reading anything, claims the result file exclusively, records an assembly failure as `NOT_RUN_INPUT`, and writes the pins with the result | `tests/unit/test_adr480_once.py` |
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
   month after the last mark. The last mark is removed and replaced by a `TerminalEvent` that carries
   the last real step's return. The class is then sold at its last mark, and the proceeds are
   reinvested in that month. A June mark is never removed, because it may be a formation price. A
   class whose last mark is a June formation close is sold there: `evaluate_adr480` ranks it with
   the other members, then drops it from both legs' holdings at that formation, so it is never held
   in the following month and adds no held month to the carried-share denominator. It is not bought
   into the new target. An existing prior-year lot is sold by the June rebalance, and the unchanged
   account charges the resulting sale and reinvestment turnover; no duplicate forced-sale cost is
   added. ADR-454's account books any terminal event on
   the bar after its date (a session in ADR-454, a month here), which would otherwise leave the
   proceeds in cash for July (FINDING-389's synthetic witness). Formations are June only, so a June
   last mark is always a formation close.
   A class that ADR-478 lists as pending with kind `acquired` (Andeavor, Broadcom, El Paso) has no
   ending step, but it falls back in the same way (`pending_acquisitions`).
5. **No ending** (§2.5(c)). No event is made. If the class is held, its missing price makes the
   account refuse (`NOT_RUN_INPUT`).
6. **A non-ending step without a return** refuses at once (§2.7).
7. **Dates.** Each month is dated at its last XNYS session, from the ADR-457 calendar. ADR-454's June
   formation close is the last session on or before 30 June, and the account requires the formation
   date in the price index. A month with no session refuses.
8. **Carried share** (`carried_shares`, §2.6), for one leg and the year after each formation:
   - numerator: carried months of the leg's names in that June-year;
   - denominator: the months after the formation, through the next one, in which each name has a
     price, plus one for each terminal event that falls due in the year.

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

## Still to build before the freeze

- FSDS filings and SIC for 2011–2026 (`fsds_filings.read_fsds_zip`, `sic_records`). The quarterly
  zips are not in the repository; they are fetched and pinned at the freeze, and no GP value is
  computed before the run.
- The freeze commit: the pin values for `adr480_once.PINNED`, the FSDS zip pins, the building commit
  (§2.10), a short script that loads the pinned calendar and FSDS and calls `run_once`, and
  recording ADR-454 as `NOT_RUN_INPUT`.
