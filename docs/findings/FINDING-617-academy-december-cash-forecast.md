# FINDING-617: Academy's December cash forecast has been close, but this year it needs a strong holiday quarter

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** Academy's December and March releases, 2020 to 2026 (SEC); no share price
- **Follows** the [Academy page](../equity/ASO-2026-12-23/README.md)

**Answer: in the three years with a cash forecast in December, the year ended within $12M of its middle.** That supports the page's starting margin of 4.6 %, which rests on this year's forecast of about
$380M. It is only three years, and the forecast asks more of the holiday quarter than most years delivered.

## The record

The [rule](../evidence/FINDING-617/rule.md) was written before I read the older releases. Cash is what operations bring in after investment, by the company's own definition.

| Fiscal year | Sales against the December forecast | Adjusted earnings per share | Cash for the year | Cash in the holiday quarter, $M |
|---|---|---|---|---|
| 2020 | none given | none given | none given | 135 |
| 2021 | +1.0 % | +4.7 % (unadjusted) | none given | 141 |
| 2022 | −1.0 % | +1.7 % | none given | 214 |
| 2023 | +0.3 % | −2.3 % | +$5M | 179 |
| 2024 | +0.3 % | +1.2 % | +$12M | 90 |
| 2025 | −1.0 % | −2.0 % | −$12M | 144 |

- **Sales have never been more than 1 % away.** Earnings per share fell short of the middle in two of five years, by about 2 %.
- **This year needs $164M from the holiday quarter.** Two of the six years reached that. The median quarter, $142M, would give about $358M for the year.

## What it means for the page

- **The starting point holds.** Even at $358M the starting margin would be about 4.2 % instead of 4.6 %, and the base return would hardly change (11.4 % instead of 11.5 % a year). What counts is the
  margin at the end, 4.8 %, and this check says nothing about that.
- **The page's own mark is far enough away.** It calls the case broken if cash without the $84M of tariff refunds is below $260M. That needs a holiday quarter under $128M, which happened once in six years.
- **In March,** compare the holiday quarter with $164M first. Below $128M, the case is broken. Between the two, read whether stock or supplier bills explain it.

No input changes.

## Limits

- Three forecasts are very few, and I expected them to be close: half the quarter has passed when the company gives them.
- The forecasts are for the whole company. They do not say whether stores open for more than a year are growing, which is the page's main worry.

Figures: [`forecasts.csv`](../evidence/FINDING-617/forecasts.csv). Script: [`forecasts.py`](../evidence/FINDING-617/forecasts.py).
