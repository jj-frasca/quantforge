# ADR-558 — Full moons, magnetic storms and weeks when the Senate does not vote

- **Status** Accepted; frozen before any result of the ideas was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-553

## Context

No idea in the ledger rests on moods that have nothing to do with money, or on whether Congress can act. Published papers make a claim for each, and their data ended long ago. The signals are free, exact and older than any trader's model. That makes them cheap to test, though not likely to work.

## The ideas

Each holds US shares worth 150 % of the money on good days and 50 % on the others.

| Idea | Good days | Cause, as the authors argue it | Paper |
|---|---|---|---|
| `new_moon` | More than seven calendar days from a full moon | A full moon lowers moods, and people then pay less for shares. | Yuan, Zheng and Zhu (2006), 48 countries, January 1973 to July 2001 |
| `quiet_field` | Not within two to seven days after a magnetic storm | Storms lower moods, and people blame the economy for it. | Krivelyova and Robotti (2003) |
| `congress_away` | Weeks, Monday to Sunday, in which the Senate holds no recorded vote | When no law can pass, none can hurt companies. | Ferguson and Witte (2005 and 2006), Dow Jones 1897 to 2004 |

- **The moon rule is the paper's 15-day window.**
- **The storm rule is my own.** I read only that paper's summary, which speaks of the week after a storm. A storm is a day with an Ap figure of 30 or more.
- **The Senate rule is my own too.** I know the paper from reports about it. Votes stand in for "in session", because short meetings without business count as sessions.

## Options considered

1. These three, with 150 % and 50 %. Chosen: the size is ADR-553's, and every signal is public and exact.
2. Clouds over New York. The effect is within one day, so nobody could trade it after seeing the sky.
3. House votes as well. That needs thousands of pages, and long breaks mostly coincide.
4. The seven-day moon window. That would be a second setting.

## The data

- **Moon:** computed from the main terms of Meeus's formula. Tests compare five dates with known full moons.
- **Magnetic field:** daily Ap from the GFZ Helmholtz Centre for Geosciences (Matzka and others 2021), under a Creative Commons BY 4.0 licence. Kept in `docs/evidence/ADR-558/field.csv`.
- **Votes:** the Senate's own lists of recorded votes, in the public domain. Kept in `docs/evidence/ADR-558/votes.csv`.
- **Shares and bills:** Kenneth French's daily file, by its registered checksum.

**What I have seen already.** The papers' main claims, and the general history of US shares since 2005. No result of the ideas.

**Known flaws.**

- Many mood stories have been tried on share prices, and those that failed were seldom published.
- **Weeks without votes are known in advance only in part.** The Senate publishes its calendar, but breaks were sometimes cut short or made longer. The test treats every one as known at the Friday before.
- Weeks without votes include holidays such as Thanksgiving and Christmas, when shares have often risen. The idea gets part of that.
- Recent Ap figures are first estimates and may change a little.
- Storms are rare, so `quiet_field` holds 150 % on most days. The test of return for risk is there to stop plain borrowing from passing.

## The test, run once from January 2005 to October 2026

- All three share one span, which starts after the paper's data for the moon and for Congress. I did not find the storm paper's last year; the paper is from 2003.
- Trades are at the close before the first day they apply to. Costs: 0.02 % of each trade, and bills plus 0.5 % a year on borrowed money.
- Daily gains are added up by month. The rule is ADR-535's, with the same code: more than the market, more for each unit of risk, the larger p-value at or below 0.05 after adjusting for three ideas, and a gain in both halves.
- **What to expect:** I put the chance that any passes at about one in fifteen.
- A supported idea is not a lead. It would need a second test on other countries and a test against the S&P 500 that counts every idea tried, now 202.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted good days (49 %, 85 % and 32 % of 5,492) and changes (539, 312 and 375). It printed no return.

## Consequences

- I will not try other windows, storm limits or sizes on these years.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script, tests and tables. The finding stays.
