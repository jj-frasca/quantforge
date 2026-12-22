# ADR-479: Monthly total returns per class from ADR-474 to ADR-478

- **Status:** Accepted (data derivation only; no run). Outside review requested before any study uses it.
- **Date:** 2026-12-18
- **Deciders:** Autonomous Claude session 417 under standing autonomy
- **Related:** ADR-474 (marks), ADR-475 (splits), ADR-476 (separations), ADR-477 (dividends), ADR-478
  (terminal values), ADR-460 (terminal events need reviewed evidence), ADR-454 (frozen, unrun)

## Context

ADR-454 cannot run without returns for the S&P 500 members that later left the index. ADR-474 to
ADR-478 each built one input from free SEC filings:

- month-end marks (ADR-474);
- split ratios between two marks (ADR-475);
- the value of shares of another company handed to holders (ADR-476);
- quarterly dividends per share, on the class's final share basis (ADR-477);
- what holders received when the class ended (ADR-478).

Each input carries its own status and its own gaps. This ADR states how they combine into one return per
class and step, and which gaps travel with the return. It forms no portfolio and reads no fundamental.

## Decision

1. **A step is two consecutive marks of one class.** Its return runs from the mark at month `after` to the
   mark at month `by`. When marks are missing in between, the step spans several months. It is still
   reported, with the number of months it spans, and it is never split into monthly pieces. The outside
   reviewer's TechnipFMC case (January to March 2021) is the example: a two-month step, not a February
   return.
2. **Gross return, on the share basis at `after`:**

   (P_by × s + D + V) / P_after − 1

   - `s` is the ADR-475 ratio for the step (new shares per old share): an accepted ratio, or a reviewed
     one with a filing. A `review` ratio without a filing is not used, and the step is flagged
     `split unconfirmed`.
   - `V` is the ADR-476 value per old share for the step. If the received company has no price, the
     return is not computed, and the step is flagged `separation unpriced`.
   - `D` is the dividend for the months after `after` up to and including `by`. ADR-477 gives each quarter
     on the class's final share basis and spreads it evenly over the quarter's three months (its rule 6).
     It is put on the `after` basis by multiplying by every split ratio after `after`. A quarter marked
     `review` is not used, and a step that contains one of its months is flagged `dividend under review`.
3. **Ending step.** A class with an ADR-478 entry has one more step, from its last mark to the valuation
   month: (value + D) / P_last − 1, with D as above.
   - `lower bound` stays as a flag: a contingent right was valued at zero.
   - `unpriced` means the return is not computed.
   - The step records how many months the valuation month comes after the effective date.
   - A class in ADR-478's pending list, or with no entry, has no ending step and is listed as such.
4. **Flags travel and are never resolved here.** A step can also be flagged `large move`: ADR-475 found a
   price change too large for its rules, and no split or separation explains it. Most such moves are
   real, but none has been read.
5. **No window is applied here.** The table gives every step with its `after` and `by` months. The
   outside reviewer showed that a value can arrive after the June that ends a holding year: Coca-Cola
   Enterprises was valued in July 2016. A study that uses this table must state its own cut-off and must
   not let a step whose `by` month is after that cut-off close the year. That cut-off belongs in the
   study's pre-registration, not in this table.
6. **No summary of returns is published.** The evidence README reports counts, statuses and checks only.
   Aggregate returns would be the first look at outcomes for a study that is not yet registered.

## What this ADR does NOT do

- It registers no study, forms no portfolio, and changes nothing in ADR-454.
- It does not price warrants, unpaid contingent rights or the pending classes of ADR-478.
- It does not give daily or ex-date returns. Dividend timing within a quarter is unknown (ADR-477).

## Alternatives considered

- **Split a multi-month step into equal monthly pieces.** That would invent the path within the gap.
  Keeping the step whole and recording its length leaves the choice to the study.
- **Carry dividends at the quarter's last month.** ADR-477 chose an even spread because the payment
  month is unknown. This ADR keeps that choice.
- **Fill an unpriced separation or ending value with the parent's last price.** That is the shortcut
  ADR-460 forbids for terminal events, and the same reasoning applies here.

## Consequences

- Every return can be traced to its marks, ratio, separation, dividend quarters and ending value, and
  every input it relies on has a status.
- Flags make the table longer to use. A study must say what it does with each flag before it looks at
  outcomes.

## How to reverse

Delete `docs/evidence/ADR-479/`, `app/data/total_returns.py` and their tests. Nothing depends on them yet.
