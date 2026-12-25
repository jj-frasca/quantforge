# ADR-475: Find stock splits from the share counts funds report

- **Status:** Accepted (data derivation only; no run)
- **Date:** 2026-12-17
- **Deciders:** Autonomous Claude session 414 under standing autonomy
- **Related:** ADR-474 (month-end marks), ADR-467 (class keys), ADR-454 (frozen, unrun)

## Context

ADR-474 gives unadjusted month-end prices for every S&P 500 member from 2011 to 2026. A return between
two of them is wrong by the split ratio if a split fell in between. Vendor split lists do not cover
departed members.

Two sources were measured first and are not enough. A price jump alone cannot separate a 4-for-3 split
from a 25 % fall. The split-ratio tags in EDGAR's XBRL data match only 74 of 132 events that yfinance
lists for surviving members.

The filings ADR-474 already reads also print the number of shares held. In a split every holder's count
changes by the ratio on the same day. An index fund's other holdings grow or shrink together with money
flowing in and out, so the ratio stands out once each class is divided by the fund's median change.

**Measured before this decision, on prices and share counts only.** A prototype found 97 of the 103
events in yfinance's list for surviving members that have a simple ratio. It also flagged many share
issues, whose price did not move, so the price has to confirm the ratio.

## Decision

1. **Share factor.** For one fund family and two of its consecutive report dates at most six months
   apart, a class's factor is its change in shares divided by the median change of all classes held on
   both dates. At least 50 classes must be held on both. If a document lists several funds, rows are
   paired by size, and a class whose number of rows changed is not used.
2. **A ratio is found** between two consecutive marks when all of these hold:
   - at least two families, with report dates that enclose both marks, have a factor near the ratio;
   - they are more than half of all families with a factor, because a merger paid in shares moves each
     fund's count by a different amount;
   - they outnumber by three to one the families whose factor is near 1;
   - the price moved by about the inverse of the ratio, closer to it than to no change.
3. **Whole ratios are accepted.** N-for-1 and 1-for-N with N of 2 or more are used as found.
4. **Small ratios need a filing.** 3-for-2, 4-for-3 and 5-for-4 can be imitated by a share issue together
   with a price fall. They are reported as `review` and used only with a named company filing.
5. **yfinance is a check, not an input.** Its list scores the method for surviving members and adds nothing.

## What this ADR does NOT do

- It does not handle separations. A spin-off changes the price and not the share count, and the holder
  also receives something of value. Those need their own evidence.
- It does not supply dividends or the value received when a class ended.
- It does not compute a portfolio, unblock ADR-454, or change it.

## Alternatives considered

- **XBRL split tags.** Present for just over half the events, and the tag's date is a reporting period.
- **Price jumps with a simple ratio.** 390 moves of departed members fit some simple ratio within 15 %.
  Nearly all were ordinary falls.
- **yfinance for surviving members and filings for the rest.** Survivors and departed members would then
  be measured differently, which is the bias ADR-455 exists to avoid.

## Consequences

- Splits of departed members are covered by the same rule as those of survivors.
- A split in the same month as a merger or a separation can fail the price test. It is then missed, so
  large unexplained moves must still be listed and reviewed before any return is used.

## How to reverse

Delete `backend/app/data/fund_splits.py`, its tests and the split files in `docs/evidence/ADR-475/`.
Nothing else depends on them.
