# FINDING-622: Crocs' direct sales are no better early sign than its total sales

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** 55 quarterly results releases of Crocs, 2013 to 2026 (SEC); no share price
- **Follows** [FINDING-457](FINDING-457-heydude-direct-demand.md) and the [Crocs page](../equity/CROX-2026-12-23/README.md)

**Answer: no.** The page calls growth in Crocs' own shops and websites a stronger sign of demand than sales to other retailers. That is right as far as it goes: wholesale growth was the worst forecast of
the three. But direct sales told no more about the next two quarters than the growth of total sales did, which is the simplest figure of all.

## The test

The [rule](../evidence/FINDING-622/rule.md) was written before I read the older tables. Each figure is used as the forecast for the growth of all Crocs-brand sales two quarters later. HEYDUDE is left out. To
pass, direct sales had to be 10 % more accurate than both others.

| Average error, percentage points | Total sales | Direct sales | Wholesale | Cases |
|---|---|---|---|---|
| Two quarters ahead | 11.9 | 11.8 | 15.0 | 53 |
| The same, without results in 2020 and 2021 | 7.7 | 8.2 | 10.1 | 45 |
| One quarter ahead | 7.2 | 7.3 | 10.1 | 54 |
| The same, without results in 2020 and 2021 | 4.6 | 6.2 | 6.5 | 46 |

I had expected direct sales to win.

- **HEYDUDE gives no support either.** In 13 cases since 2023, direct sales were the worst of the three, with an error of 26 points against 18 for total sales.
- **The gap between the channels is wide today.** In the last three quarters direct sales of the Crocs brand grew 12.9 %, 12.9 % and 8.2 %, while wholesale fell 6.5 %, 5.0 % and 0.5 %. Total sales grew 0.8 %, 4.3 % and 4.4 %.

## What it means for the page

- **Use the total.** Crocs-brand sales grew 4.4 % last quarter. That is near the 3 % a year in the base case, and it is the best simple guide the record offers. The 8 % to 13 % in the direct channel is no reason to
  assume more.
- **HEYDUDE's 6 % rise deserves the same treatment.** The page doubts it because direct sales were flat. The doubt may be right, but this record does not support it as a forecast.
- **The marks stay.** They ask for growth in North America and at HEYDUDE. No input changes.

## Limits

- One company. Neighbouring quarters overlap, so 53 cases hold far fewer separate ups and downs.
- Direct sales include new shops. Growth from the same shops could be a better sign, but the releases do not give it on one basis.
- A shift from wholesale to direct sales, such as taking over a distributor, moves both figures without any change in demand.

This is the second early sign that failed against the plain trend, after First American's orders ([FINDING-613](FINDING-613-commercial-orders-do-not-foretell-revenue.md)).

Figures: [`channels.csv`](../evidence/FINDING-622/channels.csv). Script: [`channels.py`](../evidence/FINDING-622/channels.py).
