# AGCO (AGCO): 2026-12-24

**View: a good business near the bottom of its cycle, but the price already expects the recovery.** At $100.16 (2026-12-24) the base case returns about +2.2 % a year for three years, against an assumed 8 % for the index.
If the farm slump lasts to 2029, most of the money is lost.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

AGCO makes tractors, combines and farm technology under the names Fendt, Massey Ferguson, Valtra and PTx.

| $M | 2023 | 2024 | 2025 | Nine months to September 2026 |
|---|---|---|---|---|
| Revenue | 14,412 | 11,662 | 10,082 | 7,215 |
| Operating profit | 1,700 | −122 | 596 | 338 |
| Net profit | 1,171 | −425 | 727 | 184 |
| Operating cash | 1,103 | 690 | 988 | −218 |

- **Farmers are buying few machines.** Management puts world demand at about 83 % of a normal year, below the last low point. Last quarter sales fell 9 %.
- **Europe earns nearly all the profit.** It made $657M in nine months. North America lost $62M and Latin America $55M.
- **2025 profit is flattered by a one-off.** AGCO made $252M from selling its stake in the Indian tractor maker TAFE. The 2024 loss came mostly from write-downs and a business it sold.
- **Dealers still hold too many machines** in the Americas: almost seven months of sales in North America, against a target of six, and almost five in Latin America, against three.
- **Hackers got into the farm technology business in November.** Some PTx plants stopped and some orders cannot be filled. The company says this is likely to hurt 2026 results materially, but not yet by how much. Its yearly forecast is from before the attack.
- **It has $2.7B of debt and $415M of cash.** Cash is lowest in September and usually rises by the end of the year. It has also sold $1.7B of money owed by dealers to its finance partners. That is not counted as debt.
- **It bought back about $400M of shares this year,** 5 % of the company.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −1 % | +4.5 % | +8 % |
| Final owner-earnings margin (about 4.3 % today) | 3.5 % | 6 % | 8 % |
| Exit multiple of owner earnings, before debt | 10 | 12 | 13 |
| Outside owners, pensions and other costs, $M | 500 | 300 | 295 |
| Value per share | $24 | $107 | $187 |
| **Return a year from $100.16** | **−37.9 %** | **+2.2 %** | **+23.1 %** |
| Highest price today that earns 10 % a year | $18 | $80 | $140 |

**The trend most likely to break the base case** is that the farm slump lasts. Revenue falls 4 % a year, Europe weakens too, and the margin drops to 2.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Farm slump lasts, exit multiple 10 | −68.5 % | $2 |
| Farm slump lasts, exit multiple 12 | −54.3 % | $7 |
| Base business, exit multiple 10 | −4.6 % | $65 |

They are in `inputs-slump.json`, written before either file was run.

- **The slump case is harsh.** Its margin is well below this year's, which is already a poor one. It shows how much the debt matters if profit falls again, and it leaves out the cash AGCO would get from holding fewer machines.
- **Owner earnings today are about $440M, my estimate.** I start from the company's forecast of a 7 % adjusted operating margin. Then I take off the cost of selling dealer loans, restructuring and tax, and add back the write-off of past purchases.
- **So the business costs about 22 times today's owner earnings,** counting its debt. That falls to about 14 times the base case's 2029 earnings.
- **Similar companies.** Yearly owner earnings must end about 59 % higher. In the past, 37 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).
- **One point on the final multiple is worth about $10 a share.**

`ledger.json` lists the cash, the debt and the other costs (ADR-512). My $300M allowance for costs is mostly cancelled by the cash that normally arrives each autumn.

## What would change the view

**It becomes attractive if** the price falls to about $80, or if orders in Europe and North America rise together for two quarters.

**The base case is broken if** any of these happens:
- Europe's sales fall more than 10 % in a year;
- the 2027 forecast shows an adjusted operating margin below 7 %;
- free cash flow for 2026 comes in below $290M, the low end of the forecast.

**Next review:** early February 2027, with full-year results, the 2027 forecast and the cost of the computer attack.

## Sources

Annual report of February 2026; third-quarter report, results and call of October 2026; loan change of November 2026; notice of the computer attack of December 2026.
