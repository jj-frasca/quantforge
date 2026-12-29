# ADR-531 — Does demand that follows from people's ages reach share prices late?

- **Status** Accepted; frozen before any return was compared with this data
- **Date** 2026-12-29
- **Deciders** Claude session #458, on Joe's direction of 2026-12-25
- **Relates to** ADR-499, ADR-528, ADR-530

## Context

People of different ages buy different things. The number of 40-year-olds ten years from now is almost
known today, because they are alive and 30. So part of each industry's demand can be seen years ahead.

DellaVigna and Pollet (2007, *American Economic Review*) found that US industries whose demand would
grow most between five and ten years ahead earned more in the following year, in data to 2003.
Demand growth in the nearest five years was already priced. Their reading is that investors look only
a few years ahead. The project has never tested this, and 23 more years have passed since.

## The idea

`ageing_demand`, one setting: hold the industries whose demand will grow most, by ages alone, from the
fifth to the tenth year ahead.

1. Take the people in each five-year age group. Move each group up by five years, twice. Multiply by the share
   that remained, or the growth from immigration, when the same step was last taken. Nobody yet unborn counts,
   because the youngest heads of household in the tenth year are ten to fourteen today.
2. Give each age group what it spends per person on the industry's goods in the 2024 survey.
3. The score is the growth in total spending between the fifth and the tenth year.

## Options considered

1. One idea with the paper's horizon, tested once on the whole span. Chosen.
2. Also test the first five years. The paper found nothing there, so it would only add a try.
3. Use only the years after the paper. That is 23 years, too few for an idea that changes its choice slowly.
   Both halves must agree instead, and the second half starts in 1991.
4. Use a survey from each decade. The first yearly survey by age is from 1984, so earlier decades need a
   later one anyway.

## The data

- **People:** United Nations, *World Population Prospects 2024*, US population by five-year age group, both
  sexes, 1950 to 2024, under [CC BY 3.0 IGO](https://population.un.org/wpp/). Saved unchanged for the US in
  `docs/evidence/ADR-531/population.csv`. The full file's SHA-256 is
  `a04d7d1486a5eb2832cc812d599448f0a71e8ac9e1e7e6fa4066673d6a2487cd`.
- **Spending:** Bureau of Labor Statistics, Consumer Expenditure Survey 2024, table 1300, in the public domain.
  The 28 lines used are in `spending.csv`, next to the French industry I gave each to, by name and before any return
  was seen. Insurance has three lines. SHA-256 of the table: `0abaa86afa5d2b226c21952ff958a2c5300287b2b1fefc115a452f361a55ba86`.
- **Timing:** a year's count is used from the end of the next year.
- **Returns:** the same French industry and market files as ADR-499.

**Known flaws.**

- **Spending by age is from 2024.** Nobody in 1957 knew it, and habits differed. This can add noise and some hindsight.
- Children are counted through their parents' age.
- Today's population history is revised, mostly for immigration.
- The scores move slowly, so 70 years hold only a few separate bets. A pass would be weak evidence, and so would a failure.
- The paper's result to 2003 is known to me, and its years overlap much of this span.

## The rule and the test

Each month, hold the 10 industries that rank highest of the 26 paired, in equal parts. Trading costs 0.1 % of
each amount bought or sold, and the portfolio pays it out of its own money. The run stops if a
held industry has no return, or if fewer than 20 industries can be ranked. One run covers January 1957
to October 2026.

The idea is **supported** only if all of these hold:

1. its p-value against the whole US market, by ADR-499's test, is at or below 0.05;
2. its gap to the market is positive in both halves of the span;
3. it also beats the 26 industries held in equal parts.

The return weighted by market value is reported and decides nothing.

## What a result would mean

- **Support is not a lead.** A new record would first compare it with the S&P 500 total
  return, look at the years after 2003 alone, and apply every gate, including the
  count of all ideas tried. Forward evidence would come after that.
- **Failure ends the idea.** I will not try other horizons, surveys or pairs.

## Consequences

- No gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tables and tests. The finding stays.
