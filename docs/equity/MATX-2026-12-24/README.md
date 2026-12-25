# Matson, Inc. (MATX): 2026-12-24

**View: a strong niche near a peak; wait for about $139 to $160.** At $197.43 (2026-12-24) the base case returns about 2.6 % a year for three years, against an assumed 8 % for the index.
If China freight rates collapse, the loss is 17 % to 20 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Matson carries containers from the US West Coast to Hawaii, Alaska and Guam. It also runs a fast service from China and south-east Asia to California. US law, the Jones Act, keeps foreign ships off the Hawaii and Alaska routes. The China route is open to everyone.

| $M | 2022 | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|---|
| Revenue | 4,343 | 3,095 | 3,422 | 3,344 | 3,693 |
| Operating profit | 1,354 | 343 | 551 | 500 | 619 |
| Net income | 1,064 | 297 | 476 | 445 | 538 |
| Cash from operations | 1,272 | 510 | 768 | 547 | 638 |

- **China drives the profit.** Operating profit rose 59 % last quarter, mainly because China volume rose 16 % and rates were high. Matson does not publish the China service's own profit.
- **The home routes are flat or shrinking.** In nine months volume fell 2.3 % to Hawaii and 3.1 % to Alaska.
- **It expects a strong finish.** Operating profit in the fourth quarter should be about 50 % above last year's $144M. High rates should last into early 2027.
- **Part of this is temporary, by its own account.** Storms and crowded Asian ports tied up ships. Management lists new large ships and a return to the Red Sea route as possible changes in 2027.
- **Rates have already eased.** Drewry put Shanghai to Los Angeles at $6,523 per large container on December 10, down 3 % in a week.
- **It buys back many shares:** about 34 % of them since August 2021, for $1.4B.
- **Three new ships are nearly paid for.** It still owes about $332M and has set aside $299M.
- **The law is under pressure.** A waiver lets foreign ships carry fuel and fertiliser between US ports until February 14, 2027. It does not cover Matson's containers.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | −3 % | +1 % | +4 % |
| Owner earnings margin (12.8 % today) | 8.5 % | 11 % | 14 % |
| Price ÷ owner earnings at the end | 11 | 12.5 | 14 |
| Value per share | $135 | $214 | $322 |
| **Return a year from $197.43** | **−11.9 %** | **+2.6 %** | **+17.7 %** |
| Highest price today that earns 10 % a year | $101 | $160 | $242 |

**The trend most likely to break the base case** is China rates falling hard. Revenue returns to about its 2023 level and the margin drops to 7 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| China rates collapse, exit multiple 10.5 | −20.4 % | $75 |
| China rates collapse, exit multiple 12.5 | −16.7 % | $86 |
| Base business, exit multiple 10.5 | −2.0 % | $139 |

They are in `inputs-rates.json`, written before either file was run.

- **Today's 12.8 %** is about $475M: operating profit of the last 12 months after 21 % tax, less $15M because replacing ships costs more than their depreciation.
- **The base margin of 11 %** is lower than today's, because 2026 has been unusually good. By the same measure I get about 8.5 % for 2023, 12.5 % for 2024 and 11.5 % for 2025.
- **The bad case's 7 %** is below 2023 but above 2016 to 2019, when it was about 4.5 % to 6.5 %.
- **The multiple of 12.5** is close to today's 12.8.
- **Cash of $521M** includes the $299M set aside for ships. The $332M still owed for them is counted as a claim.
- **Shares** are 29.9M: 29.6M in September plus staff awards. Later buybacks are not counted.

## Compared with Kirby

| | Matson | [Kirby](../KEX-2026-12-24/README.md) |
|---|---|---|
| What the Jones Act protects | Hawaii and Alaska, but not China | all of its barges |
| Main source of growth | China rates | barge prices and power systems |
| Whole company ÷ owner earnings | 12.8 | 18.8 |
| Debt less cash | more cash than debt | about $1.0B |
| Base return a year | +2.6 % | +8.8 % |
| Return in the bad case | −20 % to −17 % | −29 % to −23 % |

**I prefer Kirby at today's prices.** Its profit rests on tight supply that should last longer. Matson looks cheaper only because its profit is near a peak. The bad cases are my own and are not exactly alike.

## What would change the view

**It becomes attractive if** the price is near $139, where even a multiple of 10.5 earns 10 %. It also does if operating profit stays above $600M in a year without storms or port jams, and the price is below $175.

**The base case is broken if** any of these happens:
- operating profit in the first half of 2027 is below the same half of 2025;
- a new law exempts Hawaii or Alaska from the Jones Act;
- China volume falls for two quarters while the new ships arrive.

**Next review:** late February 2027, with full-year results and the 2027 outlook.

## Limits

- China and home profits are not reported apart, so I cannot say how low profit falls without the China boom.
- 2021 and 2022 show how high rates can go. My bull case does not repeat them.
- `margins.json` gives no five-year average, because the capital spending figure is missing for 2018 to 2021. Its yearly figures count the new ships in full, so 2025 looks weak.
- One point of exit multiple moves the value by about $14 a share.

## Sources

SEC EDGAR, CIK 3453 (`facts.json` holds annual figures with accession numbers):
- Results and outlook, quarter to 2026-09-30: 0001104659-26-122673; 10-Q: 0001104659-26-122987; 10-K for 2025: 0001104659-26-020944
- Results call, 2026-11-04 (transcript, stockanalysis.com). Share price: Yahoo close
- [Drewry container index](https://www.drewry.co.uk/supply-chain-advisors/supply-chain-expertise/world-container-index-assessed-by-drewry); [waiver extended to February, gCaptain](https://gcaptain.com/jones-act-waiver-extended-another-90-days-as-u-s-maritime-groups-sound-alarm/)
