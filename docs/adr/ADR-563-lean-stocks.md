# ADR-563 — Industries with little in stock or full order books

- **Status** Accepted; frozen before any result of the ideas was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-508, ADR-530, ADR-535, ADR-562

## Context

Goods pile up when managers expected to sell more than they did. Price cuts follow, and investors may be slow to see it. Thomas and Zhang (2002) found that companies whose stocks grew most had low returns later. I found no paper that tests this between industries with the government's monthly figures.

New orders are the other side. They show coming sales before a company reports them.

## The ideas

Each holds a few industries in equal parts, in place of US shares, and chooses again each month.

| Idea | Score | Holds |
|---|---|---|
| `lean_stocks` | How much faster sales grew than goods in stock, over a year. Sales are those of the last three months. | 10 of 30 |
| `full_order_books` | New orders of the last 12 months divided by sales of the same months. | 4 of 12 |

Only makers of lasting goods report orders, so the second idea has 12 industries. Each has one setting. Ties keep the alphabetical order.

**Trades** use figures three months old. The slowest of the three reports appears about seven weeks after its month. The third month covers most delays.

## Options considered

1. Growth over a year. Chosen: it removes the seasons without a model.
2. The plain ratio of stocks to sales. It mostly tells one kind of business from another.
3. Seasonally adjusted figures. Their factors are worked out later, with months the investor did not yet have.

## The data

- **Stocks, sales and orders:** three monthly surveys of the US Census Bureau, in the public domain: manufacturers, wholesalers and retailers. January 1992 to October 2026, no month missing, not adjusted for the seasons. Kept in `docs/evidence/ADR-563/stocks.csv`.
- **Industries, US shares and bills:** Kenneth French's files, by their registered checksums.

I matched each survey line to an industry by what it makes or sells, before any return was computed:

| Industry | Survey lines | Industry | Survey lines |
|---|---|---|---|
| Agric | wholesale farm products (4245) | Mach | 33S |
| Food | 11S | ElcEq | 35S without 35B |
| Soda, Beer | 12A for both | Autos | MVP |
| Smoke | 12B | Aero | NAP and DAP |
| Hshld | 37S and 35B | Ships | 36Z |
| Clths | 15S and 16S | Guns | DEF |
| MedEq | 39S | Oil | 24S |
| Drugs | 25B | Hardw | CRP |
| Chems | 25S without 25B | Chips | 34H and 34X |
| Rubbr | 26S | LabEq | 34K |
| Txtls | 13S and 14S | Books | 23S |
| BldMt | 21S and 27S | Paper, Boxes | 22S, 22B |
| Steel, FabPr | 31S, 32S | Whlsl, Rtail | all wholesale, all retail |

**What I have seen already.** Returns of these industries under many other ideas in the ledger. Producer prices (ADR-508) and output (ADR-530) of many of the same industries gave no lead. No result of these two ideas.

**Known flaws.**

- **These are the latest figures, not the first ones.** The Bureau corrects them every year, partly from later full counts. An investor saw rougher numbers.
- Shutdowns of the government delayed some reports by more than a month, in 2013, 2019 and 2025. The third month may not cover all of them.
- The surveys count factories in the US. Many of the companies also make and sell abroad.
- Some matches are loose. Oil producers are matched to refineries, and software makers are not covered at all.
- Beer and soft drinks share one line, so they rank side by side. Defence goods count in three industries.

## The test, run once from July 1993 to October 2026

- Costs: 0.1 % of each trade.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value, adjusted for two ideas, at or below 0.05, and a gain in both halves.
- **Each idea must also beat its own industries held equally.** Otherwise the choice of industries, or equal parts, would explain the gain.
- **ADR-562 is frozen on the same day and judged by itself.** Its cause and industries differ. A reader who prefers to adjust for both should multiply each p-value by 1.5 here, and by three there.
- **What to expect:** I put the chance that either passes at about one in fifteen.
- A supported idea is not a lead. It would need first-published figures and a test against the S&P 500 that counts every idea tried, then 208.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 400 months with all industries present. The first idea replaces 1.7 of its ten industries a month, the second 0.4 of its four. It printed no return.

## Consequences

- I will not try other windows, numbers of industries or matches on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and table. The finding stays.
