# ADR-557 — Calm large companies, held with borrowed money up to the market's risk

- **Status** Accepted; frozen before any result of the ideas was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-501, ADR-535, FINDING-424

## Context

Many investors want a high return but may not borrow, so they buy shares that swing a lot and push up their price. Calm shares are then too cheap for their risk. To earn that difference, an investor has to hold calm shares with borrowed money (Frazzini and Pedersen 2014).
FINDING-424 tested calm large companies without borrowing. They trailed the market from 1965 to 1999, as they should when they carry less risk. That test never opened the years after 1999, and nobody here has tested calm shares with borrowing.

## The ideas

| Idea | Holds, with borrowed money | Why it might work |
|---|---|---|
| `borrowed_calm` | the fifth of large companies whose shares swung least | Investors who may not borrow pay too much for shares that swing a lot. |
| `borrowed_low_beta` | the fifth that moved least with the market | The same. |

- **How much:** one divided by the group's own beta over the 36 months before, so that it moves as much as the market. It is never below 1 or above 2 times the money. Each idea has one setting.
- Both replace the market. They do not come on top of it.

## Options considered

1. Large companies, weighted by value. Chosen. Novy-Marx and Velikov (2022) showed that most of the published gain came from very small companies, which cost too much to trade.
2. Also owe the shares that swing most, as the paper does. Owing single shares costs fees that I cannot check.
3. Futures on top of the market. There are none on these groups.
4. The third risk sort of ADR-501, on a company's own swings. It is nearly the same as the first.

## The data

- **Returns:** Ken French's 25 portfolios by size and variance, and by size and beta. Only the largest two of five size groups are used, as in ADR-501, with its files, checksums and code. The book-value sections are cut off before reading.
- **Trades inside a group:** ADR-501's assumptions: 24.6 % a month for variance and 6 % for beta, before the part that a larger group saves.
- **Market and bills:** the registered monthly French file. All files stay outside the public repository.

**What I have seen already.** FINDING-424 for 1965 to 1999. Summaries of papers: the published strategy has weakened since 2012, and weighted by value it earned less than half as much for its risk. I know that calm shares did well from 2000 to 2010 and trailed in rises since. I have not seen a figure for these two groups after 1999.

**Known flaws.**

- The paper's own data runs to 2012, so nearly half of this span is not new.
- The limit of 2 binds in 32 % and 19 % of the months. Then the idea carries less risk than the market.
- Real funds would pay taxes on frequent trades, which are left out.

## The test, run once from January 2000 to October 2026

- Costs: 0.1 % of each trade, inside the group and for changes of size, and the bill rate plus 0.5 % a year on borrowed money.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value adjusted for two ideas at or below 0.05, and a gain in both halves.
- **What to expect:** I put the chance that any idea passes at about one in six.
- A supported idea is not a lead. It would need real funds of calm shares and a test against the S&P 500 that counts every idea tried, now 199 with ADR-555 and ADR-556.
- I read the reviewer's notes in a separate step before the run.

A check on the real files gave the sizes held: 1.17 to 2.00 times the money with a middle of 1.78 for the first idea, and 1.23 to 2.00 with 1.63 for the second. It printed no return.

## Consequences

- I will not try other groups, limits or windows on these files after 1999.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
