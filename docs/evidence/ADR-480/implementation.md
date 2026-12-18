# ADR-480 implementation record

- **Status:** DRAFT. ADR-480 is Proposed, not frozen. This record is frozen with ADR-480 in the
  freeze commit, before any gross-profitability input is read. Nothing has been run on real data.

## Built (synthetic tests only)

| ADR-480 § | Code | Tests |
|---|---|---|
| §2.1, §2.2, §2.5, §2.6 | `cross_sectional/adr480_inputs.total_return_panel` turns ADR-479 steps into a monthly total-return index per class (1.0 at the first mark), `TerminalEvent`s, carried member-month counts by June-year, and the list of last-mark fallbacks. ADR-454's account (`preregistered_account.annual_buy_and_hold_returns`) then reads the panel unchanged | `tests/unit/test_adr480_inputs.py` |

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

## Still to build before the freeze

- The 2 % caps on carried months per leg and June-year (§2.6), which depend on what each leg holds.
- Share-class choice by admitting families (§2.3).
- Input SHA-256 pins (§2.10), the runner around `evaluate_adr454` on monthly legs (§2.8), and
  recording ADR-454 as `NOT_RUN_INPUT`.
