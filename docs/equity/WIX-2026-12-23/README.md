# Wix.com (WIX): 2026-12-23

**View: worth a closer look, but the base case is hard to reach.** At $60.54 (close of 2026-12-23) the base case returns about 30 % a year for three years, against an assumed 8 % for the index. It needs the margin to double, and very few similar companies have managed that. If
its new AI product fails to keep customers, the result is between −7 % and +4 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Wix helps people and web designers build websites. In June 2025 it bought Base44, which builds apps from a written description using AI. It is based in Israel.

| | 2024 | 2025 | 9 months of 2026 |
|---|---|---|---|
| Revenue, $M | 1,761 | 1,993 | 1,674 |
| Operating profit, $M | 100 | 2 | −145 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 237 | 336 | 41 |

- **Profit has collapsed because of advertising.** Selling and marketing cost $574M in nine months, up from $362M. Most of the increase supports Base44. The company now expects cash flow of about 16 % of revenue in 2026, before stock pay and costs of the purchase. It had expected a share in the high teens.
- **Base44 is growing fast.** Customers now pay it almost $250M a year. They mostly pay by the month, so they can leave easily.
- **The older business is slowing.** Revenue rose 13 % last quarter, and Base44 was a large part of that. Sales through web designers are softer.
- **It bought back 30 % of its shares with cash and debt.** It paid $1.6B, at $92 a share, about half more than today's price.
- **It now has more debt than cash.** It owes $1.15B of notes due in 2030 and $500M to banks. It holds $1.05B.
- **ValueAct, an activist fund, owns 7 %.** It filed in November 2026 and wants to talk about strategy and spending.
- **There are now two chief executives.** Nir Zohar joined Avishai Abrahami in the job in November.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | +1 % | +9 % | +14 % |
| Final owner-earnings margin (7.2 % today) | 4 % | 14 % | 20 % |
| Exit multiple of owner earnings | 8 | 15 | 17 |
| Value per share | $5 | $132 | $253 |
| **Return a year from $60.54** | **−56.6 %** | **+29.7 %** | **+61.0 %** |
| Highest price today that earns 10 % a year | $4 | $99 | $190 |

**The trend most likely to break the base case** is customers leaving Base44. Rivals copy it, Wix must keep spending heavily on advertising, and web designers build fewer Wix sites. Revenue grows 4 % a year and the margin reaches only 9 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Base44 disappoints, exit multiple 11 | −7.4 % | $36.11 |
| Base44 disappoints, exit multiple 15 | +3.7 % | $50.66 |
| Base business, exit multiple 11 | +17.2 % | $73.16 |

They are in `inputs-base44.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): only 7 % of companies with similar margins did as well as this base case over three years, and 70 % did as badly as the
stress case. This is a strong warning: the stress case is closer to what usually happens. The evidence for the base case is that Wix's margin was 17 % in 2025, before the heavy advertising, and advertising can be cut. The comparison sees only today's low margin. Even so, I would not rely on the base case.

- **Starting margin** of 7.2 % is about $158M before interest. It is 16 % of expected 2026 revenue, less about $215M of stock pay, plus $28M of interest, less a little more tax.
- **Claims** of $150M are my estimate of what Wix still owes the founder of Base44, which depends on revenue up to 2028. The accounts showed $90M at the end of 2025, and Base44 has grown much since.
- **Base multiple** is 15, well below the company's own multiple of about 22 today, because profit is held down now.
- **Shares** are 46M: 43.0M in November plus an allowance for 3.3M unvested awards. The notes convert only above $210 a share.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** Base44 keeps growing for two quarters while advertising falls as a share of revenue, or the price falls to about $50. At that price even the stress case earns 10 % a year if the multiple holds at 15.

**The base case is broken if** any of these happens:
- the 2027 cash flow forecast is below 16 % of revenue;
- yearly payments to Base44 shrink in any quarter;
- revenue without Base44 stops growing;
- it borrows again to buy back shares or companies.

**Next review:** fourth-quarter results and the 2027 forecast in late February or early March 2027.

## Limits

- One point of margin changes the value by about $10 a share.
- Wix collects many subscriptions in advance: $911M is already paid for services it still has to deliver. If sales shrink, cash falls faster than revenue.
- `facts.json` has only yearly figures. The 2026 figures come from company releases and are not audited. The 2024 and 2025 capital spending comes from the 20-F.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked when the debt falls due on 2026-12-24. No input changed.

- **The $500M bank loan is short-term.** It comes from a facility that ends in March 2027, and September's balance sheet lists it as due within a year ([FINDING-419](../../findings/FINDING-419-debt-due-inside-the-forecast.md)).
  Wix has pledged a $120M deposit and 1 billion shekels of Israeli government bills to the bank, so part of its $1.05B is not free to use. Repaying the
  loan would leave about $545M of cash. The limit on the loan is two times yearly free cash flow, and Wix is at about 1.4 times by its own forecast.
- **Wix raised $260M in March** by selling 3.3 million shares and rights to buy 0.8 million more at $104.73. My share count includes the shares. The rights matter only above
  that price. The buyers may start selling in March 2027.

## Sources

SEC EDGAR, CIK 1576789 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and 2026 forecast: 0001628280-26-072477
- Share count: 0001628280-26-074714
- 20-F for 2025 (awards, notes, Base44 payments): 0001628280-26-015222
- ValueAct's stake: 0001418812-26-000003
