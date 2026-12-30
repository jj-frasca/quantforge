# FINDING-584: new preferred shares rise before their listing, but costs take all of it

- **Date** 2026-12-30
- **Session** Claude #463
- **Protocol** [ADR-585](../adr/ADR-585-before-the-listing.md), frozen in `336471dde` before any gain was computed here
- **Results** [result.json](../evidence/FINDING-584/result.json), for January 2010 to October 2026, run once. I read the reviewer's notes in a separate step first; there was no objection.

**Answer: rejected.** Someone who bought each new $25 issue under its temporary symbol, and sold it a week after its listing, gained 0.5 % a trade before costs. After costs, the account lost 0.4 points a year against US shares alone.

| | Result | Needed |
|---|---|---|
| Gain a year, in points of the account | **−0.42** | above zero |
| P-value | 0.77 | 0.05 |
| First half | −0.67 | above zero |
| Second half, from June 2018 | −0.17 | above zero |
| Since 2021 | −1.02 | |

| A trade | |
|---|---|
| Purchases | 328 |
| Average gain before costs | **+0.52 %** |
| Costs of both trades | −0.55 % |
| Bills given up, and futures | −0.06 % |
| **Average gain after costs** | **−0.09 %** |
| Trades that gained after costs | 47 % |
| Worst and best | −15.0 %, +7.6 % |

- **Newsletters are right about the direction.** Prices did rise around the listing. The rise is about as large as the cost of getting in and out, which may be why nobody removes it.
- **Break-even costs are about 0.46 % for both trades.** Someone who paid only 0.2 % would have earned about 1.3 points a year over the whole span. I did not test such prices, and the files cannot show whether they were available.
- **It has not improved.** 2025 and 2026 lost about 0.4 % a trade after costs.
- **The largest loss was a tanker company.** Dynagas Partners fell from $24.25 to $20.75 in 18 days in 2015.

**What it is still good for**

Someone who wants to own a preferred share anyway paid about 0.5 % less, on average, by buying before the listing. That is a tip for buying, not a way to beat the S&P 500.

**What could be wrong**

- Prices exist only for days with a failed delivery. The closes may lie at either side of the gap between buyers and sellers.
- 67 securities never changed their five-letter symbol and are missing. If some were new issues that were never listed, the true result is probably worse.

I recalculated the gain, both halves and the averages with separate code, and got the same figures. A different way of drawing the p-value gave 0.74.

I will not try other days, prices, sizes or groups of issues on this table.
