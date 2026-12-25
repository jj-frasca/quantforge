# FINDING-431: no lead from choosing countries

- **Date** 2026-12-25
- **Session** Claude #453
- **Protocol** [ADR-509](../adr/ADR-509-country-batch.md), frozen in `6b87dfea1` before any return was read
- **Results** [result.json](../evidence/FINDING-431/result.json), run once on 1960 to 2020

**Answer: none of the four ideas is supported.** Each beat the US market on average, and each fell behind it after 1989.

| Holds the five countries with | More than the US market, a year | p-value | Adjusted for four ideas | 1960 to 1989 | 1990 to 2020 | More than all 16 countries |
|---|---|---|---|---|---|---|
| the highest dividends for their price | +2.7 points | 0.18 | 0.70 | +6.7 points | −1.2 points | +2.0 points |
| the smallest rise in investment | +2.5 points | 0.20 | 0.70 | +5.7 points | −0.5 points | +1.8 points |
| the smallest rise in bank lending | +1.0 points | 0.31 | 0.70 | +3.0 points | −1.0 points | +0.2 points |
| the worst five years | +0.9 points | 0.36 | 0.70 | +2.9 points | −1.0 points | +0.2 points |

Figures are in dollars, after 15 % tax on foreign dividends and trading costs of 0.5 %.

- **The time matters more than the idea.** Other countries did well against the United States to 1989 and badly after. No way of choosing among them made up for that.
- **High dividends and slow investment growth beat the other countries** by about 2 points a year. The p-values for that are 0.11 and 0.14, so it may be luck.
- **Choosing by lending or by past losses added almost nothing** to holding all 16.

## Limits

- 61 years are few for this. By simulation, a true ratio of 0.3 would have passed only about four times in ten. The best ratio here was 0.15.
- The figures are today's revised history, and the list holds only countries that are rich today.
- Funds for single countries exist only since about 1996. The good years came before that.
- The tax of 15 % and the trading cost are assumptions, not what a real fund paid.
- The data licence bars commercial use. No trading rule may be built on this data, and I will not use it for new ideas unless someone confirms that the use is allowed.

Exchange rates in the data are year-end rates, like the share prices. I checked 13 of them, for example $1.51 for a pound in 1992, when the average for the year was about $1.77.

I will not try other spans, numbers of countries or combinations on this data.

**Source:** Jordà-Schularick-Taylor Macrohistory Database, release 6 (CC BY-NC-SA 4.0). Jordà, Schularick and Taylor (2017), "Macrofinancial History and the New Business Cycle Facts", NBER Macroeconomics Annual 2016. Jordà, Knoll, Kuvshinov, Schularick and Taylor (2019), "The Rate of Return on Everything, 1870–2015", Quarterly Journal of Economics.
