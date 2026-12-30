# FINDING-623: H&R Block still has the most room for error, and First American has less than it seemed

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** Published pages and findings only; prices are those on the pages, 23 and 24 December
- **Follows** [FINDING-511](FINDING-511-four-companies-left-after-every-check.md)

**Answer: growth is not what decides these four; the profit margin is.** On 28 December four companies were left after every check. I worked out how far growth or margin could fall before each base case
stops earning 10 % a year, and how often the company's past margin was high enough. H&R Block passes best. First American, which loses least in its own bear case, turns out to depend most on its margin.

## How much room each one has

Every other input stays as on the page.

| | Sales growth: page | Growth that still earns 10 % | Final margin: page | Margin that still earns 10 % | Years with at least that margin |
|---|---|---|---|---|---|
| [H&R Block](../equity/HRB-2026-12-23/README.md) | 4.0 % | 0.4 % | 18.0 % | 16.2 % | 9 of the last 10 |
| [Progress Software](../equity/PRGS-2026-12-23/README.md) | 0.0 % | −2.0 % | 22.0 % | 20.7 % | 9 of the last 10 |
| [Grand Canyon](../equity/LOPE-2026-12-23/README.md) | 4.0 % | 2.3 % | 21.0 % | 20.0 % | 5 of the last 7 |
| [First American](../equity/FAF-2026-12-24/README.md) | 2.5 % | −0.1 % | 9.3 % | 8.6 % | 6 of the last 10 |

## If growth is slow and the margin is weak

I took the average of the two weakest margins of the last five years, and the slow growth that today's findings support. This is a test and not a forecast, and I chose it after seeing the margins.

| | Growth a year | Final margin | Return a year |
|---|---|---|---|
| Progress Software | −0.8 %: one year 2.5 % short, then flat ([FINDING-619](FINDING-619-progress-misses-sales-not-cash.md)) | 21.4 % | +10.3 % |
| H&R Block | 0.8 %: ten seasons ([FINDING-612](FINDING-612-hr-block-prices-and-clients.md)) | 17.7 % | +9.8 % |
| Grand Canyon | 2 %: online growth slows to 3 % ([FINDING-616](FINDING-616-grand-canyon-sales-lag-its-students.md)) | 19.2 % | +6.8 % |
| First American | 0 %, my assumption | 4.5 % | −16.4 % |

- **H&R Block** would still earn more than the 8 % assumed for the index. This fits what FINDING-511 said.
- **Progress looks as good here only because the test leaves out its real risks:** debt larger than its market value, and an open case over stolen data. With a $300M settlement the base return falls to 8.7 %.
- **Grand Canyon** keeps more than a Treasury note pays (4.86 %), but not 8 %.
- **First American** is the surprise. Its bear case ends with a margin of 7.1 %, well above 4.5 %. In 2022 and 2023, when few houses were sold, the margin was 6.8 % and 2.2 %. A single such year does little harm. The low
  result needs that slump to last until 2029.

## What it changes

- **The order becomes H&R Block, Grand Canyon, then First American.** Progress stays apart until its report on 19 January, because of its debt.
- **First American's margin is the figure to watch,** more than its orders, which foretell little ([FINDING-613](FINDING-613-commercial-orders-do-not-foretell-revenue.md)). A full-year margin under 8.6 % in 2027 would put the 10 % in doubt.
- **None is a buy yet.** No input, target or view changes. This is research with assumed cases, not advice.

## Limits

- Past margins come from cash flow and swing with timing. The pages adjust some of them, so compare them roughly.
- H&R Block's margin is before the cost of buying back franchises, about one more point a year.
- The test moves one or two inputs. In a real slump the multiple would probably fall as well.

Script: [`room.py`](../evidence/FINDING-623/room.py).
