# Haverty's (HVT): 2026-12-24

**View: wait, better near $17 to $20.** At $21.68 (2026-12-24) the base case returns about 7.8 % a year for three years, against an assumed 8 % for the index.
If housing stays weak, the loss is 14 % to 18 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Haverty's sells furniture and mattresses in 18 states, mostly in the South. It should have 133 stores by the end of 2026.

| $M | 2022 | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|---|
| Sales | 1,047 | 862 | 723 | 759 | 789 |
| Net profit | 89 | 56 | 20 | 20 | 24 |
| Operating cash | 51 | 97 | 59 | 53 | 60 |
| Capital spending | 28 | 53 | 32 | 20 | 27 |

- **Sales are growing in a weak market.** Sales in existing stores rose 4.1 % last quarter. New orders there rose 2.3 %, so growth may slow.
- **Profit has had help.** Tariff refunds added $4.7M before tax this year. Last quarter's margin was 60.7 % without them, against 60.3 % a year earlier.
- **It owes no money and holds $120M of cash.** Customers have paid $46M of that in advance.
- **It owns some of its stores.** Its land, buildings and equipment stand in the books at $183M, about $11 a share. The reports I read do not say what the land would sell for. In October it sold one Atlanta store for $2.6M, five times its book value.
- **The dividend costs more than the profit I count.** It pays $1.32 a share a year, about $21M or 6.1 % of the price. After removing refunds and interest, the stores earn about $15M a year.
- **It buys back shares:** $17M so far in 2026, at about $23 each.
- **The tariff on imported sofas is due to rise from 25 % to 30 % on January 1, 2027.** Trade groups have asked for a delay. Haverty's buys most of its sofas from US makers. Its other furniture mostly comes from Asia.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −3 % | +3 % | +5.5 % |
| Final owner-earnings margin (about 1.9 % today) | 0.8 % | 3.0 % | 4.5 % |
| Exit multiple of owner earnings | 8 | 11 | 12 |
| Taken off the cash, $M | 58 | 37 | 22 |
| Value per share | $9 | $27 | $43 |
| **Return a year from $21.68** | **−26.8 %** | **+7.8 %** | **+26.0 %** |
| Highest price today that earns 10 % a year | $6 | $20 | $33 |

**The trend most likely to break the base case** is a housing market that stays weak:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Housing stays weak, exit multiple 8 | −18.3 % | $9 |
| Housing stays weak, exit multiple 11 | −14.2 % | $10 |
| Base business, exit multiple 8 | +1.0 % | $17 |

They are in `inputs-housing.json`, written before either file was run.

- **Owner earnings** are operating cash less capital spending and stock pay, after tax. The 1.9 % today is my estimate without refunds, interest or changes in deposits.
- **The base margin of 3.0 %** compares with a five-year average of 3.5 % (`margins.json`). That average includes interest on the cash.
- **Housing stays weak** means sales fall 1 % a year and the margin is 1.3 %.
- **Cash is $122.9M:** the September balance and the Atlanta store.
- **Taken off the cash, base $37M:** $15M that the stores need, $15M of customer deposits that shrink with orders and $7M of pensions for managers. `ledger.json` lists every item for each case (ADR-512).
- **The cases give no extra value to the land,** so the bear case may be too low.
- **Shares** are 16.1M, including staff awards.

## Compared with Ethan Allen

| | Haverty's | [Ethan Allen](../ETD-2026-12-24/README.md) |
|---|---|---|
| Sales last quarter | +4.5 % | −12 % |
| Orders last quarter | +2.8 % | −1.2 % |
| Base return a year | +7.8 % | +13.1 % |
| Loss if the main risk happens | −18 % to −14 % | −30 % to −27 % |

Haverty's is the healthier business today. Ethan Allen costs less, but its repair has only begun.

## What would change the view

**It becomes attractive if** the price falls to $20 or lower while orders keep growing, or the margin passes 3 % without refunds.

**The base case is broken if** any of these happens:
- orders in existing stores fall for two quarters in a row;
- the gross margin drops below 59.5 % after the sofa tariff rises;
- cash falls below $90M without extra buybacks.

**Next review:** late February 2027, with full-year results.

## Sources

Reports to the SEC of January, February and November 2026. The tariff date is from the National Association of Home Builders, December 2026.
