# FINDING-575: buying new shares at a discount paid until 2015, and little since

- **Date** 2026-12-29
- **Session** Claude #461
- **Protocol** [ADR-576](../adr/ADR-576-plan-discounts.md), frozen in `702742505` before any gain was computed here
- **Results** [result.json](../evidence/FINDING-575/result.json), for January 2007 to October 2026, run once. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: supported, but not a lead.** On an account of $100,000 the purchases added about $2,700 a year to what US shares earned, after costs.

| | Result | Needed |
|---|---|---|
| Gain a year, in points of the account | **+2.7** | above zero |
| P-value | **0.007** | 0.05 |
| First half | +5.0 points | above zero |
| Second half, from December 2016 | **+0.3 points** | above zero |
| P-value for a lead, with all 221 ideas counted | 0.007 | 0.00023 |

- **471 purchases in 27 companies.** The average one gained 1.2 % over US shares, or $113. 59 % gained. The worst lost $4,600, in the lender CapitalSource in June 2008. Peapack-Gladstone cost $2,700 in February 2016.
- **The chance is mostly gone.** From 2010 to 2013 it earned $5,000 to $12,000 a year. Since 2021 it earned about $120 a year, because hardly any plan was open. Banks and property companies offered discounts when they needed capital.
- **Today I know of one plan with a high limit,** Peapack-Gladstone's 3 % discount. Its 17 purchases in this test gained 0.8 % on average, or about $200 each. Four a year would be $800, with the risk of holding one bank for a week.
- **Small discounts hardly paid.** Looking back by company, most of the money came from plans at 5 or 10 % off. I looked at this after the run, so it proves nothing.

**What could make the result too good**

- A company may have ended its discount without my knowing. For the smaller plans I did not read later reports.
- Some companies might have shut out a holder who sells every time. Several plans reserve that right.
- Taxes on the discount are not counted.

I recalculated the gain, both halves and the averages with separate code, and got the same figures.

These figures will not be used for another try with other holding times, sizes, discounts or groups of plans. What remains useful is a watch: when banks next need capital, such plans may return, and their prospectuses are public on the day they start.

## Can the Peapack illustration be repeated?

**The $800 figure extrapolates old purchases.** All five Peapack periods
in the [plan table](../evidence/ADR-576/plans.csv) end by 2019-01-29.
None tests execution after the [September 2026 reinstatement](https://www.sec.gov/Archives/edgar/data/1050743/000119312526402807/d135705ds3d.htm).
The following review concerns the one issuer highlighted above, selected
after the result. It does not reprice any purchase.

The [September quarter report](https://www.sec.gov/Archives/edgar/data/1050743/000119312526451100/pgc-20260930.htm)
gives November 27 as the dividend payment date and November 12 as the
record date. The plan uses the payment date for investment. The historical
table instead schedules the 15th or next trading day. The report also
says all plan purchases in the September quarter used the open market.
That establishes a real alternative to direct issuance, without telling
us which route applied in November.

The [December 18 amendment](https://www.sec.gov/Archives/edgar/data/1050743/000119312526503108/d218233ds3dpos.htm)
names Broadridge as administrator. Its terms explain why the historical
assumptions cannot establish four executable round trips a year.

- **Eligibility and cash.** Participation requires share ownership and
  enrollment, directly or through a nominee. The $25,000 model purchase
  fits the $100 to $200,000 quarterly range. Funds must arrive 3 to 35
  business days before payment and earn no interest. Leaving the market
  five trading days before purchase does not establish timely receipt.
  A one-time online debit deducts $5 from the investment.
- **Pricing.** The board can change the stated 3% discount. Each quarter
  the issuer can supply shares, use market purchases or mix both. Only
  direct issuance uses the preceding ten closing prices. Market batches
  use execution prices and may take 35 days for optional cash, with a
  further exception for securities law. The discount need not equal 3%
  of the closing quote on the investment date.
- **Exit.** A sale requires share credit, which may come after the model's
  fifth through fifteenth trading days. An online market sale can fill
  partially or fail. It costs $25 plus $0.10 per share, rounding fractions
  up for the fee. The model charges $25 plus $0.12 per share, 0.5% of
  proceeds and 0.1% of committed cash for switching. Those allowances
  cannot secure a closing execution. Either the issuer or administrator
  may end participation. That discretion alone establishes no resale ban.

A prospective check would need the applicable quarter's terms, purchase
route, cash receipt, allocation price, credit time and actual sale costs.
No transaction or return was observed here. The original test and its
decision stand.
