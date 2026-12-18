# ADR-480 implementation record

- **Status:** DRAFT. ADR-480 is Proposed, not frozen. This record is frozen with ADR-480 in the
  freeze commit, before any gross-profitability input is read. Nothing has been run on real data.

## Built (synthetic tests only)

| ADR-480 § | Code | Tests |
|---|---|---|
| §2.1, §2.2, §2.5, §2.6 | `cross_sectional/adr480_inputs.total_return_panel` turns ADR-479 steps into a monthly total-return index per class (1.0 at the first mark), `TerminalEvent`s, carried member-month counts by June-year, and the list of last-mark fallbacks. ADR-454's account (`preregistered_account.annual_buy_and_hold_returns`) then reads the panel unchanged | `tests/unit/test_adr480_inputs.py` |
| §2.6 | `adr480_inputs.carried_shares`: carried over held member-months, per leg and June-year | same |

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
   class whose last mark is a June is sold there, with no return in the following month.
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

## Still to build before the freeze

- The assembly that builds members (family counts as `dollar_volume`), runs both legs through the
  account, and applies the 2 % carried-share test.
- Input SHA-256 pins (§2.10), the runner around `evaluate_adr454` on monthly legs (§2.8), and
  recording ADR-454 as `NOT_RUN_INPUT`.
