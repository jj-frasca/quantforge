# CVR Partners (UAN): 2026-12-24

**View: too expensive; look again between $58 and $68.** At $93.90 (2026-12-24) the base case loses about 1 % a year for three years, against an assumed gain of 8 % for the index.
The price only works if war keeps fertiliser scarce. If supply returns, the loss is 19 % to 24 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

CVR Partners makes nitrogen fertiliser at two plants, in Kansas and Illinois. It is a partnership: it pays almost no company tax and hands most of its spare cash to unit holders, who pay the tax themselves.

| $M | 2021 | 2022 | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|---|---|
| Revenue | 533 | 836 | 681 | 525 | 606 | 659 |
| Operating profit | 134 | 320 | 201 | 90 | 129 | 136 |
| Net income | 78 | 287 | 172 | 61 | 99 | 106 |

- **It lost money in every year from 2016 to 2020.** Profit since then has come from high fertiliser prices.
- **The third quarter lost $11M,** because the Illinois plant was shut for planned maintenance. That cost $27M. The next long shutdown is due in 2028.
- **Prices moved in different directions.** Ammonia sold for 20 % more than a year before. Its main product, a liquid fertiliser called UAN, sold for 11 % less.
- **Payouts swing widely.** They were $281M in 2023, $71M in 2024 and $126M in 2025.
- **It owes $571M.** Of that, $550M is due in June 2028, within the three years of these cases.
- **The top team has changed.** The chief executive left in June 2026, the finance chief is interim, and the chief legal officer leaves on about 28 December.

## How much of the profit comes from the war?

- **Fighting near the strait of Hormuz lifted prices in spring 2026.** Urea, the most traded nitrogen fertiliser, reached about $710 a ton at New Orleans in April. It was about $395 in December, below the $470 of before the war.
- **American makers still have a large cost advantage.** Gas costs about $3 per unit in America, and was $28 in Europe in November. European plants have cut output.
- **That advantage can shrink fast.** Management says supply from the Middle East is slowly recovering and Chinese exports are high.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | −8 % | −3 % | +2 % |
| Cash margin before interest (27 % today) | 17 % | 23 % | 28 % |
| Price ÷ owner earnings at the end | 7 | 8 | 9 |
| Value per unit | $33 | $91 | $162 |
| **Return a year from $93.90** | **−29.1 %** | **−1.1 %** | **+19.9 %** |
| Highest price today that earns 10 % a year | $25 | $68 | $122 |

**The trend most likely to break the base case** is the return of world supply:

| | Return a year | Price that earns 10 % |
|---|---|---|
| World supply returns, exit multiple 7 | −24.4 % | $31 |
| World supply returns, exit multiple 8 | −19.2 % | $37 |
| Base business, exit multiple 7 | −6.1 % | $58 |

They are in `inputs-supply.json`, written before either file was run.

- **I changed the bear case once, after the first run.** Its margin was 14 %, below anything in the last ten years. I raised it to 17 %, which improved its return from −40 % to −29 % a year. No other number changed.
- **Cash margin** is operating cash plus interest, less capital spending, as a share of revenue. It was between 18 % and 21 % from 2016 to 2020, 35 % to 43 % from 2021 to 2023, 27 % in 2024 and 21 % in 2025.
- **Today's 27 %** spreads the cost of long shutdowns over several years and leaves out spending on growth.
- **Exit multiple:** 8 is lower than I use for LSB, because these earnings are before the tax that unit holders pay.
- **Cash** is $100M, not the $158M reported, because $43M was paid in advance by customers. I hold back a further $15M.

## Compared with LSB Industries

| | CVR Partners | [LSB Industries](../LXU-2026-12-24/README.md) |
|---|---|---|
| Price ÷ net income, last 12 months | 9.3 | 15.7 |
| Net debt ÷ market value | 47 % | 35 % |
| Main buyers | farmers | mines and industry, then farmers |
| Years the continuing business lost money, 2016 to 2025 | 5 | 6 |
| Base return a year | −1.1 % | +5.2 % |
| Loss if world supply returns | −24 % to −19 % | −44 % to −38 % |

CVR Partners has the better plants and record. LSB has more ways to grow, and it falls much further.

## What would change the view

**It becomes attractive if** the price falls below about $58, where even a multiple of 7 earns 10 %. It also does if Icahn Enterprises, which controls it, makes a fair offer. The group says it is considering options for CVR Partners, but there is no assurance of a deal.

**The base case is too low if** any of these happens:
- UAN averages above $350 a ton through 2027;
- the enlarged Illinois plant runs above 95 % of capacity for a full year;
- Europe's gas stays above $25 through 2028.

**Next review:** February 2027, with full-year results.

## Limits

- Fertiliser prices decide almost everything here, and I cannot forecast them.
- The controlling owner's interests may differ from those of other unit holders. Any deal could be on poor terms.
- One plant runs on petroleum coke, partly bought from its parent. Management may add natural gas from 2027. I count neither the cost nor the benefit.

## Sources

SEC EDGAR, CIK 1425292 (`facts.json` holds annual figures with accession numbers):
- 10-Q for the quarter to 2026-09-30: 0001425292-26-000033; results: 0001193125-26-444439; 10-K for 2025: 0001425292-26-000011
- Leadership: 0001425292-26-000025 and 0001425292-26-000035
- Results call, 2026-11-03 (transcript, stockanalysis.com)
- Gas prices: FRED (MHHNGSP, PNGASEUUSDM). Urea: trade press reports of New Orleans prices. Unit prices: Yahoo closes
