# Shift4 Payments (FOUR): 2026-12-24

**View: growing, but not cheap once its debt and all its costs are counted; look again near $25 to $30.** At $43.00 (2026-12-24) the base case returns about +4.8 % a year for three years, against an assumed 8 % for the index.
If shops lose trade and rivals cut prices, the loss is about 19 % to 47 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Shift4 handles card payments for restaurants, hotels, stadiums and luxury shops. In 2025 it bought Global Blue, which refunds sales tax to foreign shoppers.

| $M | 2023 | 2024 | 2025 | Nine months to September 2026 |
|---|---|---|---|---|
| Revenue, including fees passed on to banks and card networks | 2,565 | 3,331 | 4,180 | 3,735 |
| Operating profit | 115 | 247 | 351 | 275 |
| Net profit | 123 | 295 | 147 | 76 |
| Operating cash | 388 | 500 | 634 | 418 |

- **Payments still grow well.** After the fees it passes on, payments brought in $402M last quarter, up 18 %. All its lines together made $648M, up 9 % before currency moves and purchases.
- **It has cut its forecast.** For 2026 its yearly cash profit should be $1.11B to $1.13B, about 6 % below the first forecast. Travel is weaker, and sales at the same shops are under pressure. For 2027 it plans on "mid- to high-single-digit" growth.
- **It keeps its cash forecast of $465M to $475M,** but that number leaves out share pay and one-time costs.
- **It owes $5.5B and holds $1.2B.** It sets aside $633M of that cash for notes due in August 2027. By its own measure net debt is 3.7 times yearly cash profit.
- **It buys back shares while in debt.** It spent $511M in nine months. The board has allowed $1B more from January.
- **The founder has left the board.** Jared Isaacman became head of NASA in December 2025. He gave up his extra votes and his claim on the company's tax savings, and plans to keep most of his shares.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | +1 % | +6 % | +9 % |
| Final owner-earnings margin, before interest (about 10.6 % today) | 9 % | 11.3 % | 12.5 % |
| Exit multiple of owner earnings, debt included | 9 | 12 | 14 |
| Taken off the cash, $M | 550 | 480 | 440 |
| Value per share | $1 | $50 | $89 |
| **Return a year from $43.00** | **−76.8 %** | **+4.8 %** | **+27.6 %** |
| Highest price today that earns 10 % a year | $0 | $37 | $67 |

**The trend most likely to break the base case** is that shops lose trade and rivals cut prices. Revenue grows 2 % a year and the margin drops to 9.5 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Shops lose trade and rivals cut prices, exit multiple 9 | −47.3 % | $5 |
| Shops lose trade and rivals cut prices, exit multiple 12 | −18.6 % | $17 |
| Base business, exit multiple 9 | −14.4 % | $20 |

They are in `inputs-squeeze.json`, written before either file was run.

- **Owner earnings today are about $520M before interest, my estimate.** I start with its $470M cash forecast. I take off $91M of share pay and $45M for one-time costs, which come back each year. Then I add back about $185M of interest after tax.
- **I count 88 million shares, not 75 million.** The preferred stock turns into as many as 12.5 million shares in May 2028. If the price is above about $82 by then, it turns into fewer, so the bull case is a little low.
- **Taken off the cash, base $480M:** $227M of tax savings owed to former owners, about $98M of preferred dividends and $143M for Paramount Commerce, a Canadian payments firm it has agreed to buy. `ledger.json` lists every item (ADR-512).
- **Debt makes small changes large.** One point on the final multiple is worth about $7.50 a share, 17 % of today's price.
- **Similar companies.** Yearly owner earnings must end about 27 % higher. In the past, only 37 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).

## Compared with similar companies

| | Shift4 | [Euronet](../EEFT-2026-12-23/README.md) | [WEX](../WEX-2026-12-24/README.md) |
|---|---|---|---|
| Base case return a year | +4.8 % | +14 % | +11.5 % |
| Worst stress case | −47 % | −24 % | −31 % |

**Shift4 grows faster than either, but its price and debt leave less room for error.**

## What would change the view

**It becomes attractive if** the price falls to about $27, or if it repays debt instead of buying shares while payments grow 15 % or more.

**The base case is broken if** any of these happens:
- payments revenue after passed-on fees grows less than 10 % for two quarters;
- one-time costs do not fall in 2027;
- net debt goes above four times yearly cash profit.

**Next review:** late February 2027, with full-year results and the 2027 forecast.

## Limits

- Revenue includes fees that go straight to banks and card networks, so the margin looks low.
- I count up to $174M of later payments for Paramount Commerce as unknown, not as a cost.
- The cash forecast already gains from the tax savings, so I also take off the payments that go with them. Cash tax may rise when the savings run out.

## Sources

Annual report of February 2026; third-quarter report, shareholder letter and call of November 2026.
