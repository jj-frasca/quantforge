# ADR-536 — Four ideas that time the market by who owns shares

- **Status** Accepted; frozen before any of this data was compared with a return
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-500, ADR-534

## Context

Every quarter the Federal Reserve Board prints who owns US shares, how many companies sold or bought back, and how much is lent
against shares. Baker and Wurgler (2000, *Journal of Finance*) found poor returns after companies sold many shares. Many investors
watch the part of household money that is in shares as a sign of crowding. The project has used none of this for the whole market.
It once counted share sales by industry (ADR-499, ADR-503).

## The ideas

Each holds 150 % of the money in US shares when its measure is below the middle of the 40 quarters before, and 50 % otherwise.

| Idea | Measure | Why it might work |
|---|---|---|
| `households_out` | the part of household financial assets in shares, held directly or through funds | When households hold few shares, there are more buyers left. |
| `households_selling` | what households bought, less what they sold, in a year, against what they own | Households sell after falls, when shares are cheap. |
| `few_new_shares` | what companies sold, less what they bought back, in a year, against the value of their shares | Companies sell shares when they are dear and buy them back when cheap. |
| `little_margin` | loans by brokers to their customers, against the value of companies' shares | Shares bought with borrowed money must be sold in a fall. |

Each has one setting.

## Options considered

1. Use the same test as ADR-534, on the whole span. Chosen. The code is shared, so the rule cannot drift.
2. Measure from a fixed level, such as 40 % in shares. That level could only come from looking back.
3. Remove the long trend with a fitted line. It would use later data.
4. Test old printings of the accounts. They exist as documents, but not as one table since 1952.

## The data

- **Accounts:** Federal Reserve Board, Financial Accounts of the United States, release of December 2026, public domain, from
  federalreserve.gov. Series `FL153064486`, `FU153064105`, `LM153064105`, `FU103164105`, `LM103164105` and `FL663067005`,
  from the first quarter of 1952. They are in `docs/evidence/ADR-536/accounts.csv`.
- **When they were known:** the accounts are printed about ten weeks after a quarter. They are used three months after it.
- **Returns:** the registered monthly French market and bill file of ADR-499.

**Known flaws.**

- These are today's revised figures. An investor saw slightly different ones. A pass would need a check on old printings.
- I know that the first measure was high in 2000 and has been high since about 2018, while shares kept rising. I have computed nothing.
- All four move with share prices, so they are not four separate bets.
- Holding 150 % is research only. Taxes are left out.

## The test, run once from April 1963 to October 2026

- Costs, borrowing and the two comparisons are those of ADR-534: the market, and the market held at the idea's own average share.
- An idea is **supported** if the larger p-value, adjusted for four ideas, is at or below 0.05, and it beats the matched market in both halves.
- A supported idea is not a lead. It would need a new test on the S&P 500 that counts every idea tried.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted months and changes, and printed no return.

## Consequences

- These series will not be used for another try, whatever the result.
- `survey_timing.look` now takes the starting months as an argument. ADR-534's result does not change.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and evidence. The finding stays.
