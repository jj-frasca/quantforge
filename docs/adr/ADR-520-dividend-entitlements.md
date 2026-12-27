# ADR-520 — Separate dividend entitlement from cash availability

- **Status** Accepted for synthetic verification, 2026-12-26 Pacific
- **Deciders** Codex session 15 after independent research review
- **Related** ADR-477, ADR-479, ADR-515, ADR-516, ADR-519

## Context and alternatives

A total-return benchmark includes distributions. A security account using
raw prices must distinguish earned dividends from cash available for
reinvestment. ADR-477 describes missing ex-dates in tagged quarterly
filings. Allocating payments across months can move income across a sale.
Using shares held at the record-date close ignores settlement. Waiting
for payment erases a claim from the interim balance sheet. Use separately
verified event dates instead. No amendment to prior return conventions.

## Decision

Provide a separate, historical accounting function for one stable share
class on a constant share basis. Require an independent sequence of
trading dates and one nonnegative closing position per date in that order.
The first close is the opening inventory. Require no pre-existing unpaid
claims. Use unique event IDs, positive gross USD amounts per share and
confirmed regular cash ex-dates strictly after the opening, within the
schedule. This scope requires ex-date ≤ record date ≤ payment date.
Multiple events can share a date. Exclude splits, special
distributions, due bills, stock dividends, tax, FX and adjusted prices.
The caller must establish completeness, permissions and event identity.

Credit the previous session's closing units times the amount on each
ex-date, independent of later sales. A contractual payment date is not a
cash receipt. Record a separate confirmed end-of-day credit date if known,
no earlier than the payment date. Transfer to cash at the first session
close on or after credit, including after a weekend. Do not infer opening
buying power. Leave unpaid or post-horizon amounts outstanding and flag
past-due balances. No reinvestment or cash yield. Cumulative gross earned
must equal cumulative cash received plus outstanding claims at each close.
Do not add this ledger to a series already incorporating distributions.

## Verification fixed before implementation

Use the regular date examples from [Nasdaq Equity Trader Alert 2024-29](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2024-29).
Record/ex dates in May 2024 are 24/23, 28/24 and 29/29. No ex-date is
inferred. These are calendar examples, not issuer events. The May 22,
23, 24, 28 and 29 synthetic closing positions are 100, 0, 100, 0 and
100 shares. All three hypothetical ordinary dividends are $1 per share
with cash confirmed May 30. Hold zero at the May 30 close.

Hypothesis: applying the record-date closing-position shortcut overstates
gross income by at least $100. Require exact conservation before and
after payment, including a May 29 cutoff. Test missing credit, late and
non-session credit, same-date events and incorrect position calendars.
No price, trading cost, security outcome, strategy selection, new trial,
holdout or statistical inference. Retire the module and tests to reverse.
