# ADR-569 — Industries judged by the kinds of work their people do

- **Status** Accepted; frozen before any result of either idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-506, ADR-510, ADR-535, ADR-562

## Context

The US Labor Department publishes a yearly table of how many people work in each occupation in each industry, and what they earn. Two papers use it to explain share returns.

- **Donangelo (2014)** finds that companies whose workers can easily move to other industries earn more: about 0.2 to 0.75 % a month between the top and bottom fifth, from 1989 to 2009. Such companies must keep pay up in bad years, so their owners carry more risk. I read the thesis version.
- **Bae, Bali, Sharifkhani and Zhao (2021 draft)** find that industries follow, a month late, the returns of industries that need the same knowledge from their workers: 5.2 % a year between the top and bottom fifth weighted by value, from 1991 to April 2017.

The ledger has jobs, hours and pay (ADR-506) and links between customers and suppliers (ADR-510). It has nothing on the kinds of work.

## The ideas

Each holds ten of 44 industries in equal parts, in place of US shares, and chooses again each month.

- **`mobile_workers`** holds the industries with the most mobile workers. An occupation counts as mobile when its people are spread over many industries. An industry's figure weighs its occupations by the pay they receive, as in Donangelo's paper.
- **`shared_workers`** holds the industries whose partners rose most last month. Partners are all other industries, weighted by how alike their pay is spread over occupations (the cosine of the two lists).

**One change from the second paper:** it compares industries by areas of knowledge, from another survey. I compare occupations directly, which needs no second table and no change of codes between years.

## Options considered

1. Tables from 2003 on. Chosen: earlier ones use other industry codes and other occupations.
2. Results only after each paper's own data. That leaves 9 years for the second idea, too few to decide.
3. A yearly change in mobility. The figure hardly moves, so a change would mostly be survey noise.

## The data

- **Jobs:** the department's tables of May 2003 to May 2024 by four-digit industry, in the public domain. The derived tables and the script that builds them are in `docs/evidence/ADR-569/`.
- **When they count:** each May table counts from December of the next year. The department published some early tables many months late, and I could not confirm every date.
- **Industries:** I matched Kenneth French's industries to industry codes by what they do, before any return was computed. Left out are farming, soda (it shares a code with beer), guns, gold (it shares a code with mines), and "other".
- **Industries, US shares and bills:** Kenneth French's files, by their registered checksums.

**What I have seen already.** Returns of these industries under many other ideas in the ledger, and both papers' results. No result of these two ideas.

**Known flaws.**

- **The first idea is close to one fixed bet.** Its ten industries change about once in 30 months. Machinery, electrical equipment, metal products, cars, wholesale and tobacco are held all the time. So the test has far fewer independent choices than months.
- **The second trades a lot.** About seven of the ten industries change each month.
- From May 2017 the department merged some industry codes. The map treats merged and separate codes alike, but mobility is measured over fewer industries from then on. Only the order within a year is used.
- The department keeps back some small figures. Missing pay is filled with the occupation's average, and pay above its reporting limit with the highest pay shown.
- About half of the tested years fall inside the papers' own samples.

## The test, run once from January 2005 to October 2026

- Costs: 0.1 % of each trade.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05 after adjusting for two ideas, and a gain in both halves.
- **Each must also beat all 44 industries held equally.** Otherwise the choice of industries, or equal parts, would explain the gain.
- **What to expect:** I put the chance of a pass at about one in thirty for each.
- A supported idea is not a lead. It would need a test against the S&P 500 that counts every idea tried, then 215.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 262 months with all 44 industries present. It printed no return.

## Consequences

- I will not try other cut-offs, delays, maps or measures of likeness on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and tables. The finding stays.
