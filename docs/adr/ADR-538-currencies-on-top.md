# ADR-538 — Three ideas that hold currencies on top of shares

- **Status** Accepted; frozen before any currency return was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-537

## Context

ADR-535 opened a new kind of idea: keep all the money in US shares and add a second source of return on top. Notes were the first source.
Currencies are the other large market that anyone can hold cheaply through futures. This project has never tested them.

## The ideas

Each keeps 100 % of the money in US shares. On top it holds or owes the pound, the German mark (the euro from 1999), the yen and the Canadian dollar, in equal parts
that add up to 100 % of the money. Each currency is held (+) or owed (−), chosen at the month's end.

| Idea | Holds a currency when | Why it might work |
|---|---|---|
| `currency_carry` | its one-year yield is above the US one | Currencies with high interest rates fall less than the rate gap says (Fama 1984; Lustig and Verdelhan 2007). |
| `currency_trend` | it gained over 12 months, with interest | Central banks and slow news move exchange rates in one direction for months (Moskowitz, Ooi and Pedersen 2012). |
| `dollar_carry` | the average of the yields abroad is above the US one; all sides move together | Investors want more pay for holding other currencies when US rates are low (Lustig, Roussanov and Verdelhan 2014). |

Each has one setting.

## Options considered

1. The four currencies whose yields ADR-537 already collected. Chosen: no currency is picked for its history.
2. Add Australia, New Zealand and Switzerland. They are the best-known winners and losers of carry, so I would be choosing by what I know.
3. Hold only the single highest-yielding currency. That is one bet at a time.
4. Emerging markets. Free data is short, and trading costs are high.

## The data

- **Rates:** the Federal Reserve Board's daily noon rates, public domain, from federalreserve.gov, last day of each month. The mark is changed to euros at the official 1.95583.
  They are in `docs/evidence/ADR-538/rates.csv`.
- **Yields abroad:** the one-year yields of ADR-537's table, which stays outside the public repository. **US:** the one-year yield of ADR-535.
- A currency joins when its yields start: Japan in 1980 and Canada in 1986. A trend needs 12 more months.
- **Shares and bills:** the registered monthly French file.

**Known flaws.**

- I know that carry did well before 2008 and lost much in that year, together with shares.
- Government yields stand in for bank rates, which set the real price of holding a currency. The gap was large at times in the 1970s.
- With three European or American currencies and the yen, there are few separate bets.
- Shares and currencies together reach 200 % of the money.

## The test, run once from January 1975 to October 2026

- Costs: 0.1 % of each trade, so 0.2 % when a side turns, and 0.2 % a year for rolling the futures.
- The rule is ADR-535's, with the same code: each idea must earn more than the market and more for each unit of risk. It takes the larger p-value, adjusted for three ideas, which must be at or below
  0.05, and it must beat the market in both halves.
- A supported idea is not a lead. It would need other currencies, real futures prices, and a test against the S&P 500 that counts every idea tried.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted sides and changes, and printed no return.

## Consequences

- These rates and yields will not be used for another try on currencies, whatever the result.
- The scoring part of `bonds_on_top.look` is now a function that both tests use. On eight sets of random data, old and new code gave the same numbers.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and evidence. The finding stays.
