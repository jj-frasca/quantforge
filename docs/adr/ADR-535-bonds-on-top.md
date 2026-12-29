# ADR-535 — Three ideas that hold Treasury notes on top of shares

- **Status** Accepted; frozen before any return of these notes was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-500, ADR-534

## Context

Every idea so far changed which shares to hold, or how many. None is a lead. There is another way to beat the S&P 500: keep all the
money in shares and add a second source of return on top. Futures on Treasury notes make this cheap. This project has never tested bonds.

## The ideas

Each keeps 100 % of the money in US shares. On top it holds five-year Treasury notes worth another 100 %, paid for with borrowed money.

| Idea | Holds the notes | Why it might work |
|---|---|---|
| `bonds_on_top` | always | Notes pay more than short bills, and often rise when shares fall. |
| `bonds_when_paid` | after a month's end when the five-year yield is above the one-year yield | The extra pay is larger when long yields stand above short ones (Fama and Bliss 1987; Campbell and Shiller 1991). |
| `bonds_in_trend` | after notes beat bills over 12 months | Yields move slowly in one direction for months (Moskowitz, Ooi and Pedersen 2012). |

Each has one setting.

## Options considered

1. Five-year notes. Chosen: the yield curve file has this length for every month since 1961. Ten-year yields start only in 1971.
2. Replace some shares with notes. That lowers risk but would not be expected to beat the S&P 500 over a long time.
3. Add gold or commodities on top. The free long price series are monthly averages, which make trends look better than they were.
4. Test only recent years. The years since 2021 are too few. They are printed as well.

## The data

- **Yields:** the Federal Reserve Board's fitted zero-coupon curve (Gurkaynak, Sack and Wright), from federalreserve.gov, in the public domain.
  Month-end yields for one, four and five years are in `docs/evidence/ADR-535/yields.csv`.
- **Note return:** buy a five-year zero-coupon note at the month's end and sell it a month later. Its yield then lies between the four- and five-year yields.
- **Shares and bills:** the registered monthly French file of ADR-499.

**Known flaws.**

- **I know the broad history.** Notes did badly while yields rose to 1981 and from 2021, and well in between. I have not
  computed any figure, but I expect `bonds_on_top` to look good over the whole span. That is why both halves must agree.
- The curve is fitted, not traded, and the Board may revise it. Note futures did not exist before the 1980s.
- 200 % in total can force sales in a crisis. Taxes are left out.

## The test, run once from July 1962 to October 2026

- Borrowing costs the bill rate plus 0.5 % a year, which is more than note futures usually cost. That covers rolling the futures. Each change costs 0.1 %.
- Each idea must earn more than the market, and also more for each unit of risk (the Sharpe ratio test of ADR-500). It takes the larger of the two p-values.
- An idea is **supported** if that p-value, adjusted for three ideas, is at or below 0.05, and it beats the market in both halves.
- A supported idea is not a lead. It would need a new test on another country's notes, with real futures prices, and against the S&P 500, counting
  every idea tried.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted months and changes, and printed no return.

## Consequences

- These yields will not be used for another try on US notes, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and evidence. The finding stays.
