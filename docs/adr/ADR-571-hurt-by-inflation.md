# ADR-571 — Industries that do badly when inflation rises

- **Status** Accepted; frozen before any result of the idea was computed here. Amended once after a result was seen, see the end
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-562, ADR-570

## Context

Investors who fear inflation like shares that hold up when prices rise, and want to be paid for holding the others. Boons, Duarte, de Roon and Szymanowska (2020) test this with US shares from July 1967 to December 2014. I read their working paper.

- Shares that move most with inflation earned less than those that move least: 7.5 % a year less before 2002, and 5.4 % a year **more** after it.
- Sorted between Kenneth French's industries, the average gap was 3.4 % a year (t-value 1.95).
- They explain the turn by what inflation says about growth: bad news until about 2002, good news after.

FINDING-566 shows that long spans matter. This idea can be tested on 95 years, and 36 of them come before the paper's data.

## The idea

`hurt_by_inflation` holds ten of 49 industries in equal parts, in place of US shares, and chooses again each month.

- **The figure** is the monthly change in yearly inflation, from the unadjusted consumer price index. The paper uses a model of monthly inflation, and reports the same conclusions with simple changes.
- **The loading** is the slope of an industry's return, above bills, on that figure over the last 60 months. The ten lowest slopes are held.
- **Delay:** figures count two months after their month.

## Options considered

1. The plain rule. Chosen.
2. Changing sides when inflation starts to come before strong growth, as the paper suggests. I measured that turn with US output, before any return was computed. The sign was negative in all but about seven of the 95 years, and never turned after 1950, so it is nearly the same rule. I could have changed the measure until it turned in 2002, but that would only copy the paper's known result.
3. Taking the market's move out first, as in ADR-570. The paper does not.

## The data

- **Prices:** the Labor Department's consumer price index for all city consumers, series CUUR0000SA0, January 1913 to October 2026, from its open service and in the public domain. Kept in `docs/evidence/ADR-571/prices.csv`. Prices were not counted in October 2025, so that month and the next give no figure.
- **Industries, US shares and bills:** Kenneth French's files, by their registered checksums.

**What I have seen already.** Returns of these industries under many other ideas in the ledger, and the paper's results. No result of this idea.

**Known flaws.**

- **The paper itself says the sign turned in 2002.** The second half of the test holds 24 years after the turn, so a gain in both halves is far from sure.
- Before about 1940 many prices were collected only a few times a year, and the months between were estimated. The early figures are smoother than the truth.
- Costs of 0.1 % are too low for the 1930s. The idea trades little, so this matters less.
- Fewer industries exist early: at least 40 have a loading.

## The test, run once from September 1931 to October 2026

- Costs: 0.1 % of each trade.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **It must also beat all industries held equally.** Otherwise equal parts would explain the gain.
- ADR-569 and ADR-570 were frozen the same day on the same industries. Read this p-value times four.
- **What to expect:** I put the chance of a pass at about one in twenty.
- A supported idea is not a lead. It would need a test against the S&P 500 that counts every idea tried, then 217.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 1,142 months. About one of the ten is replaced each month, and no industry is held for more than 55 % of the time. It printed no return.

## Consequences

- I will not try other windows, delays, price figures or rules for changing sides on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and table. The finding stays.

## Amendment of 2026-12-29, made after a result was seen

The registered run stopped without a result. In June 1943 rubber had one listed company, and in July none, so the comparison with all industries held equally had no return for it. My check had counted industries when they were chosen, and not in the month after.

**The change:** an industry that has lost its last company earns nothing in that month, as in the batches of ADR-499 and later. A missing return while companies remain is still refused. The idea never held rubber in that month, so its own return, p-value and halves do not depend on this change. Only the comparison with all industries does, by about 0.02 points a year at most.

**What I had seen:** my separate recalculation does not check for missing returns. It ran in the same command and printed the idea's gain, halves and return for risk before I made this change. The idea fails there because it lost money in the second half. No setting of the idea was changed.
