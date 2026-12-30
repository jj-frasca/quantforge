# FINDING-613: First American's new orders say little about its commercial revenue two quarters later

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** 66 quarterly results releases of First American, 2010 to 2026; no share price
- **Follows** [FINDING-514](FINDING-514-first-american-has-held-its-ground.md) and the [First American page](../equity/FAF-2026-12-24/README.md)

**Answer: no, not well enough to use.** New commercial orders fell 14 % in October and 12 % in November against a year before. I wanted to know if that foretells a fall in commercial
revenue. Taking the change in orders as the forecast was only 7 % more accurate than assuming that the latest revenue trend goes on. I had asked for 10 %.

## The test

The [rule](../evidence/FINDING-613/rule.md) was written before I read any quarterly order figure, and it ran once. For each quarter it forecasts the change in commercial revenue two quarters later,
against the year before.

| Average error, percentage points | Trend goes on | Same change as orders | No change | Cases |
|---|---|---|---|---|
| Two quarters ahead | 19.4 | 18.1 | 22.3 | 64 |
| The same, without results in 2020 and 2021 | 15.5 | 15.1 | 19.4 | 56 |
| One quarter ahead | 13.4 | 16.1 | 22.5 | 65 |
| The same, without results in 2020 and 2021 | 11.2 | 14.2 | 19.8 | 57 |

- **Both got the direction right equally often,** in 46 of 64 cases. One quarter ahead, the trend did better.
- **Revenue swings much more than orders,** because the size of the deals changes. Last quarter orders rose 2 % and revenue 21 %. Every error in the table is large.

## What I saw afterwards

This was not part of the rule, so it is a remark and not a result. Orders fell by 10 % or more in seven quarters, and commercial revenue was lower two quarters later each time. But these seven belong to
only two slumps, spring 2020 and late 2022 to 2023. In the third quarter of 2022 orders were down 11 % while revenue was almost flat. Two quarters later revenue was down 39 %. Of the six milder falls, of 5 % to 8 % in
2016, 2019 and 2020, five were followed by growth.

## What it means for the page

- **Its cases do not change.** The base case already assumes only 2.5 % growth a year. The "orders stay low" cases, −5.2 % to −2.0 % a year, cover a slump.
- **One autumn of weak orders is no proof of a slump, and no all-clear.** The page's own mark stays: commercial revenue down more than 15 % for two quarters breaks the base case.
- **In February,** read the revenue of the fourth quarter first. If orders for that whole quarter fell 10 % or more, treat the slump cases as more likely than I did, on the thin evidence above.

## Limits

- One company, and few separate ups and downs in 16 years.
- Until 2013 the figures covered one division only. Each change is taken inside a single release, so both years have the same scope.
- The October and November figures come from a conference. The test used whole quarters.

Figures: [`orders.csv`](../evidence/FINDING-613/orders.csv). Script: [`orders.py`](../evidence/FINDING-613/orders.py).
