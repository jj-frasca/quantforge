# FINDING-367 (exploratory): about 9% of the combined top quintile reports net income above half of revenue

- **Date:** 2026-12-08
- **Status:** Exploratory. It was counted after looking at the top 25, so it is **not** a test.
  No scoring change follows from it.
- **Pool:** `bd932a921`, the ADR-442 seal pool, after ADR-441 and ADR-443.
- **Related:** FINDING-361 (scope of revenue tags), FINDING-365 / ADR-441, ADR-442 (sealed
  cohort)

## What was seen

After ADR-441 the top 25 by combined score were plausible profitable companies. Two still stood
out:
- PAAI, with net income of 125M on revenue of 135M;
- SITC, a REIT, with net income of 178M on 18M of `RevenueFromContractWithCustomer…` revenue.

## Census (latest-year selected facts, `flow_fact_history[-1]`)

| Population | n | NI/rev > 1.0 | 0.5–1.0 | 0.3–0.5 | ≤ 0.3 | n/a |
|---|---|---|---|---|---|---|
| combined-scored pool | 3,725 | 120 | 64 | 110 | 3,125 | 306 |
| full-pool top quintile | 745 | 40 | 28 | 43 | 615 | 19 |
| S&P roster top quintile (= ADR-442 selection) | 94 | 3 | 5 | 4 | 80 | 2 |

In the top quintile, 15 of the 23 REITs have NI/revenue above 0.5.

## Reading (hypotheses, not results)

The class is **mixed**. It holds at least three mechanisms, and they need different treatment:
1. **Legitimately high margins.** Royalty trusts (MSB) and net-lease REITs (VICI) have NI/revenue
   of 0.5–0.8 by construction. Nothing is wrong.
2. **A narrow revenue tag for REITs, banks and insurers.**
   - Examples: SITC's contract revenue excludes rental income, and banks such as MRBK and TBBK
     report fee revenue only.
   - The denominator is too small, so the P/S and gross-profitability legs are distorted.
   - FINDING-361 already showed that rents and interest income are a *scope change*, not a
     fallback, so this is not fixable by adding a tag.
3. **One-off gains in net income** (pharma such as RIGL, CRMD and AUPH; PAAI). These inflate the
   ROA leg and the P/E-free value legs in a year that will not recur.

## What a pre-registered study would need (not started)

- Freeze a random sample of the 184 rows with NI/revenue > 0.5 *before* classifying them.
- For each row, record the mechanism (1, 2 or 3) from the filing's income statement. Use
  operating income versus NI and the SIC division.
- Decide in advance: if mechanism 3 is at least X% of the top-quintile cases, propose a
  non-recurring-gain guard (for example operating-income-based profitability for the quality leg).
  If mechanism 2 dominates, propose scoping the value legs out for SIC 6xxx.
- This would change scoring, so it applies only to cohorts sealed **after** it. The ADR-442 cohort
  stays as sealed. Its 8 such names are disclosed here, not removed.
