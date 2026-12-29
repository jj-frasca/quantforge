# FINDING-578: the return table missed or miscounted dividends for 94 share classes

- **Date** 2026-12-29
- **Session** Claude #462
- **Tables** [ADR-477](../adr/ADR-477-dividends-from-xbrl-per-share-facts.md) (dividends) and [ADR-479](../evidence/ADR-479/README.md) (monthly returns), both rebuilt
- **Seen** dividends, share counts and prices only. No fundamental was read, no companies were ranked, and no portfolio was formed.

**Answer: repaired.** These tables feed the profitability study proposed in ADR-480, which has not been frozen or run. An earlier check, FINDING-572, covered prices and final payouts but not dividends.

| | Before | After |
|---|---|---|
| Years in which a surviving company paid and the table had nothing | 51 | **0** |
| Years in which it paid nothing and the table had a dividend | 37 | **19** |
| Paying years within 5 % of yfinance | 80.6 % | **85.5 %** |
| Average difference from yfinance, share of the price | 0.165 % | **0.121 %** |

These are 5,609 July-to-June years of surviving companies. Much of what remains is timing, or yfinance counting spin-offs as dividends.

**What was wrong**

- **Missing dividends.** Companies with two share classes tag each class separately, so Hershey, Tyson, Constellation Brands, Baker Hughes and Erie showed none. Plum Creek and Transocean used unusual tags. Xerox's stopped when a new holding company began to file.
- **Money that common shareholders never got.** Where only total cash was tagged, it could include preferred dividends (Citigroup, Bank of America, Allergan, SVB) or payments to partners and minority owners (BXP, Wynn, both Fox companies, News Corp).
- **One quarter read as a year.** Visa tags its quarterly rate as the total for the year, so the table held a quarter of its dividend. A new rule catches this where the quarters are tagged too.
- **Lost special dividends.** Examples are SAIC's $4.00, Vornado's $1.95 and Newmont's $0.88.

**How much it matters**

| | |
|---|---|
| Company-years whose return changed | 314 |
| Average size of those changes | 1.0 % of the price |
| Largest | +9.4 % (Transocean, 2014–15) |
| Average over all companies, by year | +0.01 % to +0.06 % |
| Average change, companies that later left the index | +1.2 % (48 company-years) |
| Average change, surviving companies | +0.4 % (266 company-years) |

The average company barely moves. A study that holds a few dozen companies could notice the change.

**What could still be wrong**

- **Two banks still show no dividend.** First Republic and Signature reported to the bank regulator, not the SEC. National Semiconductor lacks one quarter.
- **Departed companies were checked less well.** There is no yfinance history for them. I compared their tags with their cash payments, and looked for gaps and implausibly small amounts. An error that repeats in both tags would pass.
- **General Growth's payout of August 2018 is not included.** Shareholders chose between cash and new shares, and the terms need their own treatment.
- **Some quarters are a year's total divided by four,** or two rates that add up to the year. The year is right, and a single quarter can be slightly off.

I took 986 quarters for 80 share classes from 181 passages in SEC reports. A script checked that each amount, or the yearly total it belongs to, appears in the report it cites.
