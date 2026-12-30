# FINDING-612: H&R Block's price rises have cost it some clients, and still paid

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** Ten seasons from H&R Block's annual reports and the IRS counts of [FINDING-512](FINDING-512-hr-block-has-lost-ground-every-season.md); no new price of any share
- **Follows** [FINDING-512](FINDING-512-hr-block-has-lost-ground-every-season.md)

**Answer: seasons with larger price rises lost more clients, but not enough to cancel the rise.** One more point of price went with about 0.4 points fewer clients
against the market (0.3 to 0.5 when any one season is left out). That is a pattern in ten seasons, not proof of a cause. **The base case of 4 % sales growth needs the last two seasons to repeat.** Over all ten, price and clients together grew under 1 % a year.

## The ten seasons

| Season | Average charge | Clients against the market, points | Its own clients | Charge and clients together |
|---|---|---|---|---|
| 2014 | +11.9 % | −6.9 | −6.2 % | +5.0 % |
| 2015 | +4.2 % | −4.6 | −4.4 % | −0.4 % |
| 2016 | +4.2 % | −6.4 | −5.9 % | −1.9 % |
| 2017 | +1.5 % | −2.1 | −2.6 % | −1.1 % |
| 2018 | +1.7 % | −1.5 | −0.6 % | +1.1 % |
| 2019 | −4.0 % | −1.1 | −1.7 % | −5.6 % |
| 2023 | +4.0 % | −3.1 | −3.2 % | +0.7 % |
| 2024 | +4.0 % | −2.5 | −1.3 % | +2.6 % |
| 2025 | +5.1 % | −3.0 | −0.9 % | +4.2 % |
| 2026 | +4.0 % | −0.4 | −0.1 % | +3.9 % |

The charge is for offices the company owns. The clients are those of all offices, franchises included. Seasons 2020 to 2022 are left out, as in FINDING-512.

- **A price cut did not bring clients back.** In 2019 it lowered the average charge by 4 % and still trailed the market. Sales from its own offices fell 4.5 %.
- **Without 2014 the link is weaker:** 0.3 points, and random order would give as much in 8 of 100 cases. In 2014 some low-price clients left, which raises the average
  charge by itself.
- **2026 is better than the pattern.** A 4 % rise usually went with a gap near 3 points. It was 0.4.

## What it means for the page

| Sales growth a year | Margin and multiple as on the page | Margin 16 % | Margin 16 % and multiple 8 |
|---|---|---|---|
| 4 % (the page) | 13.4 % | 8.8 % | 3.9 % |
| 3 % (2023 to 2026: 2.8 %) | 12.2 % | 7.7 % | 2.8 % |
| 1 % (all ten seasons: 0.8 %) | 9.9 % | 5.5 % | 0.7 % |
| 0 % | 8.8 % | 4.3 % | −0.4 % |

*Return a year at $48.37, with the page's corrected cash.*

- **Growth alone does not break the case.** Even with no growth, the return stays near the 8 % assumed for the index, if the margin holds.
- **The margin does.** Two points less margin cost more than three points less growth each year. Cost control matters more than the client count.
- **A stretch without growth has not hurt the margin before.** From the years to April 2017 to 2019 sales grew about 1 % a year, and the cash margin averaged about 19 % in the
  four years to April 2019, with single years from 15 % to 25 %. That is before buying franchises, which took about one more point in recent years.
- **Reported sales flatter the trend a little.** Sales from its own offices and royalties together grew 5.1 % and 5.4 % in the last two years, against about 4 % from
  charge and clients. Most of the rest comes from franchises it bought: a royalty becomes the full fee.

**What changes:** a note on the H&R Block page. Its cases, target and view stay as they are.

**In May 2027:** a charge up at least 3 % with a gap of 1 point or less would be the second season better than the pattern. A gap near 3 points would mean that the
old trade-off is back, and 3 % growth is then the better guess.

## Limits

- Ten seasons, one company. Offices closed, tax law changed and rivals moved in the same years.
- The average charge also moves with the mix of clients. Losing simple returns raises it without any price rise.
- For 2014 and 2015 the company gave no average charge that I could use. I divided its fees by its returns, both from the 2015 report.
- The charge covers its own offices and the client count covers all of them, so the last column is an estimate.

Figures and filing numbers: [`prices.csv`](../evidence/FINDING-612/prices.csv). Script: [`price_and_clients.py`](../evidence/FINDING-612/price_and_clients.py).
