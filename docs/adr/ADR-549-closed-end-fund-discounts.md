# ADR-549 — Three ideas that buy closed-end funds below the value they own

- **Status** Accepted; frozen before any return of the ideas was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-541; FINDING-541 (closed-end fund exits, in review)

## Context

A closed-end fund has a fixed number of shares that trade on an exchange, so its price can differ from the value of what it owns. The typical fund trades about 6 % below that value. Holders cannot hand shares back, so the gap can last.
Papers found large gains from buying the widest gaps: Thompson (1978), Pontiff (1995), and Patro, Piccotti and Wu (2017), whose data ends in 2011. The gains may last because the funds are small. Large investors cannot use them, but a small account can.
This is the first idea in the ledger where being small is the advantage.

## The ideas

A fund's **discount** is its price over the value it owns, minus one. It is the middle one of the last five days, up to one day before the month's end. The trade is at the month's last close.

| Idea | Holds | Why it might work |
|---|---|---|
| `wide_discounts` | share funds with the widest discounts, instead of US shares | Few large investors can buy small funds, so some stay below what they own. |
| `wider_than_usual` | share funds whose discount is widest against its own average of the 12 months before, instead of US shares | Fear or neglect pushes a fund below its usual discount, and that passes. |
| `wider_than_usual_hedged` | the same among all funds, worth 50 % of the money on top of US shares; it owes four index funds (SPY, IEF, HYG, MUB) to take out the ups and downs of shares and bonds | The same, without the risk of the markets. |

- Each idea holds a fifth of the funds in equal parts. A held fund stays while it is in the lowest two fifths. Each idea has one setting.
- **Share funds** are those whose value moved with SPY over the 36 months before: a correlation of at least 0.7 and at least 0.6 % for each 1 %. No fund is sorted by hand.
- The amounts owed in the four index funds come from a regression of each fund's value on them over the same 36 months.
- A fund needs 36 months of values, 12 months of discounts, and typical trading of at least $250,000 a day.

## Options considered

1. Share funds in place of US shares, and all funds hedged on top. Chosen. The first asks what an investor wants to know, whether it beats the market. The second asks whether the pattern exists.
2. Hold cheap funds and owe dear ones. Shares of many of these funds are hard or costly to borrow.
3. The papers' statistical models of a fund's discount. They have many settings.
4. Daily or weekly trades. Costs would take most of the gain.

## The data

- **Funds:** every listed company in the SEC's ticker file whose name looks like a fund and whose value Yahoo Finance carries as `X<ticker>X`: 268 funds. Three are left out for faults that can be seen without any result: FXB, where the values belong to another fund, and DHY and IGR, whose prices are only partly adjusted for a split.
- **Repairs, by one rule:** where price or value alone was adjusted for a split, the value is put on the price's basis. This touched 14 funds.
- **Check against five funds' own reports.** Market returns over 10 years: EXG 10.0 % (my table 10.1 %), NVG 4.7 % (4.8 %), GAB 13.2 % (12.9 %) and PDI 8.2 % (7.6 %). RVT shows only one year in a form I could read: 11.60 % (11.58 %), and its prices, values and payments match exactly.
  GAB had rights offerings, and I think PDI's report counts payments as reinvested below the market price. Both make my table a little lower, not higher.
- **Eligible:** 170 to 222 funds, of which 56 to 101 are share funds.
- **Shares and bills:** the registered monthly French file. The tables stay outside the public repository. Their checksums are in `backend/scripts/fund_discounts.py`.

**What I have seen already.** The papers' results to 2011. The spread of discounts at four dates (wider in early 2016, narrower in early 2020), and the returns of the five funds above. No return of any sorted group.

**Known flaws.**

- **All 268 funds still exist.** Funds that closed or merged are missing. Many of those ended at full value, which would have helped a buyer of discounts, but others shrank because they did badly. I cannot tell which effect is larger.
  The project's second reviewer (FINDING-541) shows that the last quote of such a fund is not what its holders received: some got shares of another fund, and some got a claim that paid out nearly two years later.
- Yahoo's daily values may have been corrected later.
- Many share funds own foreign shares or sell options, so they are not the US market. That weighs on the first two ideas in years when US shares led.
- HYG and MUB follow bonds only roughly, so the hedge leaves some risk.
- Rights offerings are treated as small splits, which understates the return of a holder who takes part.

## The test, run once from March 2012 to October 2026

- Every month is after the last paper's data.
- **Costs:** 0.25 % of each trade in a fund, 0.02 % in an index fund, and 0.5 % a year on everything borrowed or owed, besides the bill rate. The funds' own charges are in their prices.
- The rule is ADR-535's, with the same code: each idea must earn more than the market and more for each unit of risk. It takes the larger p-value, adjusted for three ideas, which must be at or below 0.05, and it must beat the market in both halves.
- I also report each idea against all funds that it could choose from, held in equal parts after the same costs. That shows whether choosing helped. It does not decide the verdict.
- **What to expect:** the first two ideas will probably miss, because US shares beat almost everything in these years. I put the hedged idea's chance of a pass at about one in three.
- **Limit on any result: it holds only for funds that still exist.** A pass would be recorded as "supported among surviving funds" and could go no further without a dated list of all funds and what their holders received at the end. A miss would not show that the idea fails when closed funds are counted.
- A supported idea is not a lead. It would need the funds that closed, real trading costs, and a test against the S&P 500 that counts every idea tried, now 187 with ADR-545 and ADR-548.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted funds. It printed no return.

## Consequences

- I will not try other cut-offs, windows or hedges on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
