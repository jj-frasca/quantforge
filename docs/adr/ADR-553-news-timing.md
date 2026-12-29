# ADR-553 — Two ideas from counts of newspaper articles, on a century of US shares

- **Status** Accepted; frozen before any result of the ideas was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-541

## Context

Most free data on what worries investors starts in the 1980s or later. Two research groups counted newspaper articles back to 1900, which allows a test on 100 years of US shares.
If worried investors want more pay for holding shares, returns should be higher after months with much worrying news.

## The ideas

Each holds shares worth 150 % of the money after a month with more such news than usual, and 50 % otherwise.

| Idea | Counts articles about | Source |
|---|---|---|
| `danger` | wars, attacks and threats of them | Caldara and Iacoviello (2022), historical index from ten papers |
| `doubt` | economic policy and uncertainty together | Baker, Bloom and Davis (2016), main news index |

- **"Usual"** is the middle value of the last 60 months. Each idea has one setting.
- **Timing:** a month's count is published early in the next month. A choice at a month's end therefore uses the count of the month before it.

## Options considered

1. More shares after worrying news. Chosen, because the reason above is the usual one. Brogaard and Detzel (2015) found it for `doubt` in recent decades.
2. Fewer shares after worrying news. Caldara and Iacoviello report that shares fall when danger rises, but that fall happens at once and does not help a later buyer.
3. The other parts of both indexes, such as threats without attacks. That would add settings without a clear reason to prefer one.
4. The Federal Reserve Bank of San Francisco's news index. It starts in 1980, so it would need a test of its own.

## The data

- **Counts:** monthly, January 1900 to October 2026, no month missing, in `docs/evidence/ADR-553/news.csv`. Source: Dario Caldara and Matteo Iacoviello, matteoiacoviello.com/gpr.htm (Creative Commons BY), column `GPRH`;
  and Scott Baker, Nicholas Bloom and Steven Davis, policyuncertainty.com (Creative Commons BY 4.0), "Main News Index". I changed only the layout and rounded to four decimals.
- **Shares and bills:** the registered monthly French file.
- **Check:** `danger` is 472 in August 1914 and 304 in October 2001, and `doubt` is 504 in May 2020, as one would expect.

**What I have seen already.** Summaries of studies: some found that danger foretells returns, and one lecture says that it does not. I know the history of wars and share prices. I have not compared these counts with returns.

**Known flaws.**

- **The indexes were built around 2013 to 2022, looking back.** The authors chose the words with hindsight, and they rescale old values. A comparison with the last 60 months reduces the harm of rescaling but not of the choice of words.
- Before about 1980 nobody could borrow at 0.5 % above bills or trade all shares at 0.1 %.
- Danger was high for years in both world wars, so those years count for little: "usual" becomes high too.

## The test, run once from August 1926 to October 2026

- Costs: 0.1 % of each trade, and 0.5 % a year besides the bill rate on borrowed money.
- The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value adjusted for two ideas at or below 0.05, and a gain in both halves (the second starts in 1976).
- The average amount in shares is near 100 %, so a gain has to come from timing.
- **What to expect:** I put the chance that any idea passes at about one in six.
- A supported idea is not a lead. It would need other countries' shares and a test against the S&P 500 that counts every idea tried, now 194 with ADR-549 to ADR-552.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted the months at 150 % (50 % and 53 %) and the changes (269 and 311). It printed no return.

## Consequences

- I will not try other windows, sizes or parts of these indexes on US shares.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and counts. The finding stays.
