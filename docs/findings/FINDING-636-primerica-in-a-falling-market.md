# FINDING-636: Primerica's page guessed the damage of a market slump about right

- **Date** 2026-12-30
- **Session** Claude #466
- **Data** Primerica's prospectus of March 2010 and its annual reports for 2010 to 2025, on file with the SEC; no new price
- **Follows** [the Primerica page](../equity/PRI-2026-12-24/README.md), which says that it guessed the effect of a market fall

**Answer: the guess holds up, and the recovery is the part to worry about.** The page assumes that a fall of a third in share prices takes about 40 % of the profit from funds and annuities. From 2007 to 2009 that profit fell 39 %. It took until 2017 to
pass its 2007 level again. No input or view changes.

## What happened in two slumps

| Profit before tax from funds and annuities, $M | | Compared with the peak |
|---|---|---|
| 2007 | 152 | peak |
| 2008, markets took 35 % off clients' funds | 125 | −18 % |
| 2009 | 93 | −39 % |
| 2010 | 114 | −26 % |
| 2012 | 121 | −21 % |
| 2017 | 163 | +7 % |
| 2021 | 278 | peak |
| 2022, markets took 16 % off | 246 | −11 % |
| 2023 | 243 | −13 % |
| 2024 | 302 | +9 % |

- **Profit reached its low a year after the market did.** Clients' funds rose 27 % on market gains in 2009, yet profit fell again, because people bought a third less.
- **Clients stayed.** They took out slightly more than they put in during 2009 ($37M) and 2010 ($67M), each about 0.2 % of the funds they held. Fees did not suffer from a rush for the exit.
- **Life insurance held.** Its profit was $522M in 2008 after a one-off charge of $192M, or about $713M without it, against $693M in 2007. The page's stress case assumes the same.
- **How fast it comes back depends on the slump.** After 2022 it took two years, after 2007 about ten.

## What it means

- **The stress case, −5 % to +1 % a year, stays.** It lets profit recover only by 2029, which fits the slower of the two slumps.
- **The lower figure is the more realistic one.** It uses an exit multiple of 9 instead of 11. Buyers are unlikely to pay the full multiple in 2029 if fund profit is still far below its peak.
- **One warning sign on the page is too sensitive.** It calls the case broken if clients take out more than they put in for two quarters. That happened after 2008 with tiny sums and did no lasting harm. The size matters: compare it with the 0.2 % a year of 2009 and 2010.
- **Funds matter more now.** They bring 42 % of profit before tax, so the same slump would hurt the whole company more than in 2008.

## Limits

- Two slumps are few, and both had strong recoveries in share prices.
- The company left Citigroup in 2010 and changed its insurance contracts then. Figures before and after are not fully alike. I used only the profit of funds and annuities across that break.
- 2021 is the figure restated in the 2023 report ($277.7M), so that it matches later years.

Files: [`funds.csv`](../evidence/FINDING-636/funds.csv) and [`slump.py`](../evidence/FINDING-636/slump.py).

Sources, SEC, CIK 1475922: prospectus draft of 2010-03-31 (0001193125-10-072344) and annual reports filed 2011-03-17 to 2026-02-27.
