# Finding 507 — Nasdaq can identify a split session but cannot certify delivery

**Keep the Nasdaq Daily List out of the historical account.** It is a
potential source for a corporate action calendar. The public documentation
does not establish access rights or the availability of new units to
a particular holder before trading.

## Three dates to reconcile

1. **Issuer notice.** [Nasdaq's guidance for Rule 5250(e)(6)](https://listingcenter.nasdaq.com/Material_Search.aspx?cid=16&mcd=LQ)
   requires notice of a covered distribution by public disclosure and
   at least ten calendar days before the record date. This is a deadline
   for the issuer. It gives neither the investor's receipt time nor the
   first session on the new share basis.
2. **Exchange designation.** [Nasdaq Equity 11, Rule 11140(a)](https://listingcenter.nasdaq.com/rulebook/nasdaq/rules/Nasdaq%20Equity%2011)
   assigns ex-date designation to Nasdaq Regulation or the relevant
   exchange. Paragraph (b)(1) describes the normal rule for timely small
   distributions below 25% of security value. Do not extend that shortcut
   to a two-for-one split structured as a 100% stock dividend.
   [Nasdaq's Rule 11140(b)(2) guidance](https://listingcenter.nasdaq.com/assets/RuleBook/Nasdaq/rules/Issuer_Alert_2024-001.pdf#page=1)
   places distributions of 25% or more on the first business day after
   the payable date.
3. **Delivery.** The [SEC investor guide](https://www.investor.gov/introduction-investing/investing-basics/glossary/ex-dividend-dates-when-are-you-entitled-stock-and)
   describes stock dividends going ex on the first business day after
   payment. Selling between the record date and ex-date can transfer the
   distribution to the buyer through a due bill. Counting the seller's
   record-date shares alone can therefore assign the new units to the
   wrong account. Verify the specific action and any exceptions.

## What a cleared source would still need

The [Daily List product description](https://nasdaqtrader.com/Trader.aspx?id=DailyListPD)
advertises corporate action history since 1999, split notices and a
next-day list of close adjustments. It describes a monthly subscription,
secured access and a separate licensing condition for distributors
receiving CUSIP data. No feed was requested. Public product descriptions
do not establish permission to retain history or use derived research.

If rights are established independently, reconcile every issuer action
to the listed class and exchange-designated session. Preserve the original
notice, corrections, cancellations and dated receipts. Confirm exact
new-for-old terms from the issuer. Then independently reconcile the
eligible position, delivery before trading, settlement of prior purchases
and any transferred rights. A price adjustment cannot do that work.

[ADR-526](../adr/ADR-526-forward-split-funding.md) accepts only a verified
whole forward multiple with supported delivery. Do not pass a due bill,
an unresolved fractional claim or a guessed effective session into the
ledger. Preserve unresolved classes in the coverage accounting.

Independent review preceded the documentation check. One channel, no
historical event files, security observations, trading cost estimates,
strategy trials or holdout use. No new source authorization or alpha evidence.

## Follow-up — Can depository records establish delivery?

**The ordinary split timetable can run past the first trading session.**
The May 6, 2026 [DTC Distributions Service Guide, stock distributions](https://files.dtcc.com/download/assets/Service-Guide-Distributions.pdf/88f65266369511f0b7631282bb7fa251#page=31)
covers splits that begin trading without the distribution on the business
day after payment. Its table puts normal allocation of those split shares
at ex-date + 1. The general paragraph above the table refers to the later
of ex-date + 2 and payment, subject to receipt. These descriptions differ.
Neither establishes delivery before the ex-date trade required by ADR-526.

For example, if payment is Tuesday and Wednesday is the first session in
new units, the specific row points to Thursday. Applying the split on
Thursday against Wednesday's already changed price basis would misstate
Wednesday's holdings. Crediting settled shares on Wednesday could instead
allow a sale before delivery. Keep that path unresolved unless separate
evidence supports the account's settled position before trading. The
timetable alone cannot establish whether a particular broker allowed a sale.

### Which records would resolve the gap?

- Match class, action, position type, units and time. In [DTC's distribution
  messaging guide](https://www.dtcc.com/~/media/Files/Downloads/issues/Corporate%20Actions%20Transformation/ISO_20022_EntAlloc_UG.pdf#page=18), CAPA projects a movement and CACO
  confirms one. Preserve the original confirmation, any CARE reversal and
  [subsequent confirmations](https://www.dtcc.com/~/media/Files/Downloads/issues/Corporate%20Actions%20Transformation/ISO_20022_EntAlloc_UG.pdf#page=55). A projected quantity
  cannot establish a credit. A final balance alone loses the chronology.
- Reconcile the participant movement to the beneficial account. The
  [SEC's description of street-name ownership](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-97)
  assigns customer credits to the broker. Require a separately timed
  customer posting and evidence of availability. A participant credit
  alone does not supply either.
- For ordinary cash, the [cash allocation procedure](https://files.dtcc.com/download/assets/Service-Guide-Distributions.pdf/88f65266369511f0b7631282bb7fa251#page=30)
  places funds arriving after the 3 p.m. Eastern cutoff into the following
  morning's allocation. [Later adjustments](https://files.dtcc.com/download/assets/Service-Guide-Distributions.pdf/88f65266369511f0b7631282bb7fa251#page=33) can debit
  or credit a participant. Under [ADR-520](../adr/ADR-520-dividend-entitlements.md)
  and [ADR-525](../adr/ADR-525-shared-portfolio-funding.md), substituting
  payment day for a next-day customer credit can fund a closing purchase
  one session too early. Preserve the claim until verified credit. Refer
  any unsupported correction for review instead of backdating it.

This second check used public procedures only. It established no access
or retention rights for participant histories and no historical coverage.
No account records, prices, holdouts, cost estimates or trading trials
were used. The next useful evidence would be an authorized, nonpersonal
sample linking both postings and their corrections for one event.
