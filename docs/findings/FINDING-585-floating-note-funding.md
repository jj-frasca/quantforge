# FINDING-585 — Can a floating Treasury note replace a roll of bills?

**The first 2027 issue has a matching fixed note, but no 13-week bill
settles on its funding date.** A comparison with the fixed note would
mainly ask whether resetting rates beat locking them in. It cannot tell
us what the floating note adds to a cash reserve invested in bills.

This December 30, 2026 review checks the calendar and available sources
only. No auction prices, daily accrual series or returns were collected
for a test. No trial was adopted. [ADR-548](../adr/ADR-548-notes-around-auctions.md)
traded around auctions. Here the economic question is whether the fixed
spread on a note held to maturity compensates for committing cash for
two years. A saver who might need the principal sooner faces resale risk.

## A funding mismatch before the first payment

From page 2 of Treasury's [tentative schedule](https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.pdf)
as available on December 30. The schedule changes. Confirm the actual
announcements before relying on these dates.

| Security | Announcement | Auction | Settlement | Maturity |
|---|---|---|---|---|
| Prior 13-week bill | 2027-01-21 | 2027-01-25 | 2027-01-28 | 2027-04-29 |
| Fixed two-year note | 2027-01-21 | 2027-01-25 | 2027-02-01 | 2029-01-31 |
| Floating two-year note | 2027-01-21 | 2027-01-27 | 2027-02-01 | 2029-01-31 |
| Next 13-week bill | 2027-01-28 | 2027-02-01 | 2027-02-04 | 2027-05-06 |

- Both notes are dated Sunday, January 31. Monday settlement can
  require paying one day's accrued interest even on a new issue.
  Omitting that debit counts interest the buyer did not earn.
- Cash first available February 1 misses the January bill. It sits
  for three days before the next bill settles. Eight 91-day terms
  starting February 4 end on **2029-02-01**, one day after the notes.
  This is calendar arithmetic. Future auctions and holiday adjustments
  remain unconfirmed. Crediting the full eighth redemption on January 31
  would spend money before receipt.
- One feasible design would hold all three accounts to the last actual
  redemption, leaving early proceeds idle. It would answer a different
  question from meeting a January 31 liability. For that liability the
  eight-bill comparison fails on the tentative dates.

## What a funded comparison would require

[Treasury's auction rules](https://www.treasurydirect.gov/auctions/how-auctions-work/)
give noncompetitive participants the auction clearing price. Fix the
same face amount in $100 increments and the same sufficient cash budget
before the **first** bidding deadline. The fixed auction clears first.
Choosing between notes once its price is known would give the comparison
an option the fixed bidder lacked. Charge actual settlement amounts,
keep residual cash and coupons idle, and roll only bill principal.
[TreasuryDirect](https://www.treasurydirect.gov/indiv/help/treasurydirect-help/faq/)
charges no holding fee. Verify any other costs and funding constraints
before estimating net returns.

The [auction records](https://fiscaldata.treasury.gov/datasets/treasury-securities-auctions-data/)
and [daily indexes](https://fiscaldata.treasury.gov/datasets/frn-daily-indexes/)
are covered by Fiscal Data's [open reuse terms](https://fiscaldata.treasury.gov/api-documentation/).
Match original issue, dated date and maturity. Use the full settlement
invoice and independently reconcile each quarterly payment to the daily
accruals. Under [31 CFR 356, Appendix B](https://www.law.cornell.edu/cfr/text/31/appendix-B_to_part_356),
the weekly bill discount rate is converted to a money-market yield.
The daily accrual has a zero floor and a two-business-day lockout applies
around payment or settlement. A constant spread over a weekly reset
therefore cannot be read as the gain over a bill held for 13 weeks.

**Decision after independent review — hold.** An independent record of
coupon cash still needs verification. The next useful check, subject to
clearance, is to reconcile one original issue's settlement, all eight
payments and principal to the cent before any comparison. A prospective
comparison would need a separate protocol before bidding deadlines.
Even a successful reconciliation and one complete two-year observation
would establish cash flows only. Neither supports an alpha or paper claim.
