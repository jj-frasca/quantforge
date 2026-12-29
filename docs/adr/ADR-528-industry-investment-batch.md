# ADR-528 — Three industry ideas from investment records

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-508, ADR-510

## Context

Companies that invest heavily have often earned poor returns afterwards. Titman, Wei and Xie
(2004, *Journal of Financial and Quantitative Analysis*) showed this for single companies, in
data that ended in 1996. The likely cause is that managers build most when they are too hopeful.

The Bureau of Economic Analysis publishes what each US industry invests, and how much plant it
owns, for every year since 1947. The tables are free to use. The project has never used them.

## The ideas

| Idea | Holds industries with | Why it might work |
|---|---|---|
| `slow_building` | the lowest investment, against the average of their own previous three years | Companies build most when they are too hopeful, and later returns disappoint. |
| `little_capacity` | the smallest rise in the real stock of plant over five years | Years of little building leave few rivals and too little capacity, so profits recover. |
| `more_research` | the largest rise, over five years, in the share of investment that goes to research, software and other intellectual property | Research lowers profit today, so investors may miss what it earns later. |

Each has one setting.

## Options considered

1. Test all three once on the whole span, and require both halves to agree. Chosen, as in ADR-508.
2. Screen to 1999 and confirm later. A real effect of moderate size would then pass both steps
   only about half as often.
3. Rank industries by the level of research. That would mostly pick drugs, software and
   electronics, and everybody knows today that those did well. A change is less exposed to that.
4. Use company accounts. They start in 2009, and the project's rules seal part of them.

## The data

- **Investment:** the bureau's fixed-assets tables 3.2ESI (real stock), 3.7ESI (investment) and 3.7I
  (investment in intellectual property), downloaded on 2026-12-29. The table is
  `docs/evidence/ADR-528/investment.csv.gz`, built by `backend/scripts/investment_table.py`.
- **Industries:** the script pairs 47 of Ken French's 49 industries with the bureau's by name. Real
  estate is left out because the bureau's figure is mostly homes. "Other" has no match. I chose the pairs
  without seeing a return.
- **Timing:** the bureau publishes a year's figures in the following autumn. The test uses them
  from the end of that December, 12 months after the year ended.
- **Returns:** the same French industry and market files as ADR-499.

**Known flaws.**

- The figures are today's, revised many times. The bureau carried its present industries and its
  2013 decision to count research as investment back to 1947. An investor of 1960 had
  rougher figures, or none.
- Six sets of industries share one of the bureau's, such as drugs with chemicals. They get one
  score. If the tenth place falls inside a set, the order of French's file decides.
- The bureau's figures cover private companies and foreign owners too.
- The French returns are today's revised history.

## The rule and the test

Each month, hold the 10 industries that rank highest, in equal parts. Trading costs 0.1 % of
each amount bought or sold, and the portfolio pays it out of its own money. The run stops if a
held industry has no return, or if fewer than 30 industries can be ranked. One run covers
January 1954 to October 2026 against the whole US market.

An idea is **supported** only if all of these hold:

1. its p-value, by ADR-499's test, is at or below 0.05 after Holm's adjustment for three ideas;
2. its gap to the market is positive in both halves, to May 1990 and after;
3. it also beats the 47 industries held in equal parts.

The return weighted by market value is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would first compare it with the S&P 500 total
  return and with each industry's own 12-month trend, and apply every gate, including the
  count of all ideas tried. Forward evidence would come after that.
- **Failure ends the ideas.** I will not try other spans, pairs or cut-offs.
- **Power:** by the simulation in FINDING-430, a true ratio of 0.3 passes only about half the time.
- **The returns are not new to me.** Related ideas have already failed: few share sales, the
  capital cycle from filing counts, slow hiring, and little building by country. A pass here
  would have to be read against them.

## Consequences

- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, scripts, table and tests. The finding stays.
