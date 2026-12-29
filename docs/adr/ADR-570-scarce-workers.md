# ADR-570 — Industries that do badly when workers become scarce

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-506, ADR-535, ADR-562, ADR-569

## Context

A labour market is tight when there are many job openings for each unemployed person. Kuehn, Simutin and Wang (2017) measure how each share moves with that ratio beyond the market. Shares that fall when workers become scarce earn more later: 0.47 % a month between the lowest and highest tenth, from 1954 to 2012. Their reason is that such companies carry a risk that investors want to be paid for.

They also sorted Kenneth French's industries this way. Industries with low loadings beat those with high ones by 0.34 % a month. Few such effects hold between industries, so this is a fair case for the rule used here. I read a working version of the paper.

## The idea

`hurt_by_scarce_workers` holds ten of 49 industries in equal parts, in place of US shares, and chooses again each month.

- **The figure** is the monthly change in job openings for each unemployed person, in logs.
- **The loading** comes from a regression of each industry's return on the market's return and that change, over the last 36 months with figures. The ten lowest loadings are held.
- **Delay:** figures count two months after their month, because job openings appear about six weeks later. The returns in the regression stop at the same month.
- **Cap:** changes beyond 20 % either way count as 20 %. That touches January 2009 and March to June 2020. In April 2020 the ratio fell by about three quarters, and that one month would otherwise decide the loadings until 2023. I chose the cap from the figures alone, before any loading was computed.

## Options considered

1. The Labor Department's survey of job openings, from December 2000. Chosen: it is exact, public and in the public domain.
2. A longer series that joins newspaper job advertisements to the survey, as in the paper. Its rights are unclear.
3. Holding each choice for 12 months, as in the paper. The loadings move slowly, so choosing monthly from 36-month loadings does nearly the same.

## The data

- **Job openings and unemployment:** the Labor Department's open service, series JTS000000000000000JOL and LNS13000000, December 2000 to October 2026. Kept in `docs/evidence/ADR-570/tight.csv`. Unemployment was not counted in October 2025, so November carries two months of change.
- **Industries, US shares and bills:** Kenneth French's files, by their registered checksums.

**What I have seen already.** Returns of these industries under many other ideas in the ledger, and the paper's results. No result of this idea.

**Known flaws.**

- The figures are today's corrected ones, not the first published.
- **The years are few.** March 2004 to December 2012 lies inside the paper's own sample, and only the years after it are new.
- Loadings from 36 months are noisy. Part of each choice is chance.

## The test, run once from March 2004 to October 2026

- Costs: 0.1 % of each trade.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **It must also beat all 49 industries held equally.** Otherwise equal parts would explain the gain.
- ADR-569 was frozen the same day on the same industries. Read this p-value times three.
- **What to expect:** I put the chance of a pass at about one in twenty-five.
- A supported idea is not a lead. It would need a test against the S&P 500 that counts every idea tried, then 216.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 272 months with all 49 industries present. About 1.4 of the ten are replaced each month, and no industry is held for more than 51 % of the time. It printed no return.

## Consequences

- I will not try other windows, caps, delays or labour figures as a yardstick for loadings on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and table. The finding stays.
