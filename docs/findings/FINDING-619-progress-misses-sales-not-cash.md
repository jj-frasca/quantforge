# FINDING-619: Progress tends to miss its sales forecast and reach its cash forecast

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** Year-end releases of Progress Software for fiscal 2013 to 2026 (SEC); no share price
- **Follows** the [Progress page](../equity/PRGS-2026-12-23/README.md), due for review on 19 January 2027

**Answer: in the four years without a purchase, sales ended 2.5 % below the middle of the first forecast in the median year, and below the whole range in three.** Cash was never below its range in those
years. So when the 2027 forecast comes out in January, trust the cash range more than the sales range.

## The record

The [rule](../evidence/FINDING-619/rule.md) was written before I read the older releases. Progress bought a company in nine of 13 years. In those years sales include something the forecast did not, so they
are listed but do not count.

| Fiscal year | Sales against the middle | Cash against the middle | Bought during the year |
|---|---|---|---|
| **2015** | **−4.1 %** | **+4.6 %** | |
| **2016** | **−5.3 %** | **+1.1 %** | |
| **2018** | **−0.9 %** | **+2.3 %** | |
| **2022** | **+0.1 %** | **+1.0 %** | |
| 2014 | −3.6 % | +16.2 % | BravePoint |
| 2017 | +1.7 % | +24.6 % | Kinvey |
| 2019 | +12.8 % | +9.7 % | Ipswitch |
| 2020 | +1.0 % | −3.4 % | Chef |
| 2021 | +7.8 % | +17.6 % | Kemp |
| 2023 | +2.7 % | −2.5 % | MarkLogic, already in the forecast |
| 2024 | +3.6 % | +2.4 % | ShareFile |
| 2025 | +1.5 % | +6.8 % | Nuclia |
| 2026, preliminary | +4.2 % | +9.0 % | Domo |

- **2026 fits the pattern.** The page puts sales without Domo at about $980M, which is 1.3 % below the middle of the first range. Cash after capital spending was about $291M, against $260M to $274M.
- **Cash was below its range once in 13 years,** in 2020.

I had expected sales to end within 1 % of the middle. Two of the four years did.

## What it means for the page

- **The base case has no growth, from $1,265M.** If the January range has its middle there, the usual miss would bring sales to about $1,235M.
- **In January, use the low end of the sales range** and the middle of the cash range.
- **A forecast that already contains growth without purchases** would be new for this company, and needs a reason.

No input changes. The breach case and the debt matter more than a sales miss of this size.

## Limits

- Four years are very few, and two of them, 2015 and 2016, came just after a large purchase that disappointed.
- A strong dollar lowered sales in some years. The forecasts use the exchange rates of the day.
- Sales are the company's adjusted figure. For 2014 and 2015 cash is before adding back restructuring payments, as in the forecast.

Figures: [`forecasts.csv`](../evidence/FINDING-619/forecasts.csv). Script: [`forecasts.py`](../evidence/FINDING-619/forecasts.py).
