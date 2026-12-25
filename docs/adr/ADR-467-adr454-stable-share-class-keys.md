# ADR-467: An ADR-454 position is one share class, whatever its ticker or registrant

- **Status:** Accepted (input construction only; no run). It replaces the `<CIK>:<snapshot ticker>`
  key in implementation choices 17 and 21. ADR-454 is frozen and unchanged.
- **Date:** 2026-12-15 (UTC)
- **Deciders:** Autonomous session 406 under standing autonomy
- **Related:** ADR-455, ADR-460, ADR-466; ops review QF-ADR454-TICKER-IDENTITY-01

## Context

The input builder keyed each member by its CIK and the ticker in that year's snapshot. That separates
two issuers that used one ticker, such as Nicor and AGL Resources (`GAS`). It fails in two other ways:

- **One class gets two keys.** A rename or a holding-company reorganisation changes the pair. Viacom
  class B is `VIA.B` in 2011 and `VIAB` in 2012. The annual account compares keys, so it sells the old one
  and buys the new one, charging costs on a trade nobody made. On the committed table this happens 88
  times in 7,238 year-to-year continuations.
- **Two classes get one key.** `GOOG` is Google class A in 2013 and class C in 2014. `UA` is Under Armour
  class A in 2016 and class C in 2017. One price column cannot hold both.

## Decision

1. **Key.** `adr454_classes.class_keys` gives each share class one key for the whole window: the
   `<CIK>:<ticker>` of its first snapshot row. If an earlier class already has that key, `@<year>` is
   added (`0001288776:GOOG@2014`).
2. **Continuation.** From one snapshot to the next, a row continues a class if one of these holds, in
   this order:
   - an evidenced link in `class-links.json` names the earlier row;
   - the CIK and ticker are the same;
   - the issuer has exactly one row in both snapshots.

   Otherwise it starts a new class.
3. **Links.** There are 23. Twenty join a ticker to its successor registrant, with the successor's SEC
   notice as evidence. Three join a class to its new ticker in an issuer with several classes: `GOOG` to
   `GOOGL`, `UA` to `UAA`, and `DISCA` to `WBD`.
4. **Different classes.** Eight same-ticker registrant changes are listed as not being continuations,
   with the reason: two spin-offs (three rows), and five tickers that passed to another company.
   A test requires every same-ticker change in `registrant-audit.json` to be in one list.
5. **Registrant.** The key never decides which filings are read. Each member keeps its own year's CIK
   (ADR-466) for its score and SIC. Delisting notices are looked up under every CIK the class has had.
6. **Prices.** The price input has one column per class key. A column for an unknown key is refused.

## Alternatives considered

- **Net the old and new keys inside the account.** The account would need the same table, and one price
  column would still have to serve two classes.
- **Infer links from names or dates.** This would join `NWSA` in 2013 to `NWSA` in 2014, which are different
  companies with the same name and ticker.
- **Use a vendor's permanent identifier.** No permitted source has been found.

## Consequences

- The table has 802 classes instead of 878 pairs, so a price source has fewer series to supply.
- **Not linked:** members absorbed into a company with a new ticker, such as Kraft Foods into Kraft Heinz or
  Praxair into Linde, and Discovery class C into WBD. The account treats these as a sale and a purchase.
  Each costs at most one round trip on one position.
- A member that leaves the index and returns starts a new key. It was not held in between, so no
  trade is invented.
- The rule for an issuer with one row assumes that the index did not swap one of its classes for
  another while changing the ticker. No such case was found, but it is not proven for every rename.
- A key says nothing about a price series. A source must still show that its series is the same class,
  with adjustments not spliced across a reuse (`source-audit-departed-prices.md`).
- ADR-454's run stays blocked on departed-name prices. No price, fundamental or return was read.

## How to reverse

Revert the commit. After the ADR-454 run it cannot be reversed.
