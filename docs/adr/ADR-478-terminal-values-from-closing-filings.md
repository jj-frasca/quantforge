# ADR-478: What holders received when a class ended, from closing filings

- **Status:** Accepted (data derivation only; no run)
- **Date:** 2026-12-18
- **Deciders:** Autonomous Claude session 415 under standing autonomy
- **Related:** ADR-474 (marks), ADR-475 (splits), ADR-476 (separations), ADR-477 (dividends), ADR-460
  (terminal events need reviewed evidence), ADR-454 (frozen, unrun)

## Context

A June-to-June holding needs a value at both ends. After ADR-474's second revision, 151 memberships
(144 classes) have no admitted price for the June that ends their year. Nearly all of them were
acquired. A few left the index and kept trading, and three banks failed in 2023.

ADR-460 already forbids reading a missing price as a terminal event. It requires reviewed evidence of
what happened to the class. For an acquisition, the target's closing 8-K states the consideration: "each
share ... was converted into the right to receive $27.30 in cash, without interest, and 0.3885 of an
Aetna common share" (Coventry, 2013-05-07). A search of the targets' 8-Ks in the four months after
each last mark found such a sentence for 123 of the 144 classes.

The outside reviewer proposed an event schema for corporate actions: effective and source dates, class
identifiers, exact terms, the share basis, eligibility, and when each leg is paid. This ADR follows it.

## Decision

1. **Every class without a June-end mark is classified by hand, from filings.** One of:
   - `acquired`: holders received cash, shares of another class, or both, on the effective date.
   - `failed`: the company entered receivership or bankruptcy, and its shares were cancelled or
     kept trading at a residual value.
   - `still_trading`: the class kept trading. This needs a price, not an event. It is listed and
     left without a value until a source prices it.
   - `unresolved`: no filing settles it. The membership has no end value, and the count is reported.
2. **Each `acquired` entry records**, from the closing filing: the effective date, or the filing's date
   as an upper bound when the filing does not state it; the filing's URL and date; cash per share; for each share leg, the class received (an ADR-467 key, or a name if it is
   outside the index) and the ratio; and any election or proration. Where holders could choose cash or
   shares, the entry uses the standard mixed consideration if the filing states one, and otherwise the
   cash value per share that the filing states. A choice that cannot be valued this way is
   `unresolved`.
3. **Share basis.** Terms are per target share on the date they took effect. A split after the
   target's last mark and before the effective date is applied from ADR-475 or a filing.
4. **Value.** The class's end value is the cash plus each share leg times the received class's first
   admitted ADR-474 mark on or after the effective date. A received class outside the panel is priced
   from the same fund filings as in ADR-476, and the status of that price is kept. Cash earns nothing
   between the effective date and that mark.
5. **Failed companies** need their own evidence: the receivership or plan filing, and any fund mark
   after the class stopped trading. No value is assumed.
6. **Identity.** Terms come from contemporaneous filings of the companies involved. A later filing
   that restates a predecessor under the same CIK is not used. MetroPCS, which became T-Mobile US
   through a reverse merger, is a test fixture for this.

## What this ADR does NOT do

- It computes no return. Assembling monthly total returns comes next and needs its own review.
- It does not change ADR-454, unblock it, or authorise a portfolio.
- It does not settle ADR-454's own terminal-event inputs, which remain under ADR-460.

## Alternatives considered

- **The last mark as the exit price.** A free rule, but it misses the deal premium and the moves
  between the last mark and the close. It is kept only as a flagged fallback if a later protocol
  pre-registers one.
- **Parse the consideration automatically.** Mixed, election and contingent-value deals are too varied.
  The search finds the sentence. A person reads it.
- **Vendor delisting returns.** There is no free source for departed members.

## Consequences

- Every acquired class has an exit value that can be checked against a filing.
- The table is entered by hand, so each entry is a possible error. Every entry links its source, and
  the value received is compared with the target's last mark: a value far below the last price needs a
  reason in the entry.

## How to reverse

Delete `docs/evidence/ADR-478/` and the code that reads it. Nothing else depends on them yet.
