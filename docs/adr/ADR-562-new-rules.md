# ADR-562 — Industries whose own regulators have published few new rules

- **Status** Accepted; frozen before any result of the idea was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #460, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-508, ADR-535

## Context

New rules cost companies money. Investors may be slow to notice when an industry's regulator falls quiet or becomes busy. I found no paper that tests this with the number of rules published for each industry.

The nearest papers point the other way. Ince and Ozsoylev (2020) and a paper at an NBER conference report that companies under more regulation earned higher returns later, as pay for risk. Both look at how much regulation a company bears, while this idea looks at the change. I have read only summaries of them.

## The idea

`few_new_rules` holds ten of 29 regulated industries in equal parts, in place of US shares. It chooses again each month.

- **The figure** is the number of final and proposed rules published by an industry's own regulators in the last 12 months.
- **The score** compares it with the yearly average of the five years before. The industries that fell furthest are held. Five is added to both numbers, so that two rules instead of one do not look like a doubling. Ties keep the alphabetical order.
- **Trades** use counts to the end of the month before. The Federal Register is public on the day it is printed, so nothing has to be waited for.

## Options considered

1. Rules by agency, each agency matched to industries. Chosen: the counts are exact, public, and dated.
2. A word count of the whole code of regulations by industry (RegData). It is yearly, and a model assigns the industries with later knowledge.
3. All US rules against the whole market. That times US shares with one series, and the ledger has many such failures.

## The data

- **Rules:** monthly counts by agency from the Federal Register's own open service, in the public domain. January 1995 to October 2026, no month missing. Kept in `docs/evidence/ADR-562/rules.csv`.
- **Who regulates whom:** `docs/evidence/ADR-562/regulators.csv`, 43 agencies. I chose the pairs from what each agency does, before any return was computed. Industries without a regulator of their own are left out.
- **Industries, US shares and bills:** Kenneth French's files, by their registered checksums.

**What I have seen already.** Returns of these industries under many other ideas in the ledger, and the papers' summaries. I also know that rules fell in 2017 and 2025, when new presidents took office. No result of this idea.

**Known flaws.**

- **Every rule counts as one.** Many are routine, such as orders on single aircraft types or the hours of a drawbridge. A rule that helps an industry counts like one that hurts it.
- Agencies were renamed or split. Old and new names are added together, and a rule signed by two of an industry's agencies counts twice.
- Some industries share a regulator, so they enter and leave together.
- When a new president stops rules everywhere, most scores fall together and the order says less.

## The test, run once from January 2001 to October 2026

- Costs: 0.1 % of each trade.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **It must also beat all 29 industries held equally.** Otherwise the choice of industries, or equal parts, would explain the gain.
- **What to expect:** I put the chance of a pass at about one in twenty-five.
- A supported idea is not a lead. It would need a test against the S&P 500 that counts every idea tried, then 206.
- The reviewer's notes will be read in a separate step before the run.

A check on the real files counted 310 months with all 29 industries present. About 1.3 of the ten are replaced each month, and each industry is held between 16 % and 54 % of the time. It printed no return.

## Consequences

- I will not try other windows, numbers of industries or pairs of agencies on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and tables. The finding stays.
