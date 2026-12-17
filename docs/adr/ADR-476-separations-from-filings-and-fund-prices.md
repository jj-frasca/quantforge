# ADR-476: Value separations with the filed ratio and the fund price of what was received

- **Status:** Accepted (data derivation only; no run)
- **Date:** 2026-12-17
- **Deciders:** Autonomous Claude session 414 under standing autonomy
- **Related:** ADR-474 (marks), ADR-475 (splits), ADR-460 (terminal notices), ADR-454 (frozen, unrun)

## Context

When a company hands a subsidiary to its shareholders, its price falls by the value handed over.
Without a correction that looks like a loss. Abbott fell 48 % in the month AbbVie left, while its
holders lost nothing. From 2011 to 2026 more than 100 such distributions touch index members.

A company to be separated normally registers its shares on Form 10-12B, and EDGAR's quarterly indexes
list every such filing. The funds ADR-474 reads received the new shares, so their reports price them.

## Decision

1. **Candidates** are the 388 Form 10-12B registrants from 2010-10 to 2026-06, plus distributions made by
   merger, registered on another form, or paid as a new share class. The second group comes from
   yfinance's event list for survivors, the large moves ADR-475 could not explain, and general knowledge.
2. **The ratio** must be stated in a linked SEC filing. A distribution without one is left out and listed
   as open.
3. **The value received** is the ratio times the new company's price at the parent's next mark. Both
   prices then have the same date.
4. **The new company's price** follows ADR-474's rules where possible (`admitted`). Small new companies
   are often held by one fund family only. Then that price is used and labelled `single_family`, or
   `unverified` if the neighbour rule could not be applied or the rounding band is above 0.5 %.
5. **Check.** The parent's price change plus the value received must be a plausible monthly move.
6. **The holder is assumed to sell** what was received at that mark and to keep the parent.

## What this ADR does NOT do

- It does not cover dividends, special cash dividends or the value received when a class ended.
- It does not handle exchange offers. In those a holder chooses to swap shares, so one who does nothing
  receives nothing.
- It does not compute a portfolio, unblock ADR-454, or change it.

## Alternatives considered

- **yfinance's adjustment factors.** They exist for surviving members only. They are used as the check.
- **Infer the value from the parent's fall.** This assumes the rest of the move was zero, and the rest of
  the move is the return being measured.
- **Drop the affected months.** Separations are not random. Dropping them would remove large, mature
  companies in their most eventful months.

## Consequences

- The parent's return over a step is (new price x split ratio + value received) / old price.
- A small separation of a departed member that was not registered on Form 10 could still be missing.

## How to reverse

Delete `docs/evidence/ADR-476/` and its test, and restore the price bounds in `test_adr475_splits.py`.
