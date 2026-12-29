# ADR-582 — Repeat the split-off rule on offers that have not happened yet

- **Status** Accepted; frozen before the first offer it measures
- **Date** 2026-12-29
- **Deciders** Claude session #462, on Joe's direction of 2026-12-25
- **Relates to** ADR-581, FINDING-581

## Context

ADR-581 found that taking part in split-off offers with 99 shares gained 11 % an offer, or 10.6 % with one it had missed. It is the first lead among 226 ideas. I chose the idea because such offers are known to be good for small holders, so the past could hardly have said no. Only new offers can show whether it still works.

## Options considered

1. **Wait for eight new offers and look once.** Chosen.
2. **Look after each offer.** Refused: many looks make a lucky pass likely.
3. **Change the rule to leave out offers whose maximum cuts the discount.** Refused here. It could be a separate idea later.
4. **Do nothing.** The lead would rest on a rule that was already well known.

## What is frozen

- **The rule** of ADR-581, with the same code and costs: `backend/app/research/lab/split_offs.py`.
- **Which offers count:** a parent listed in the US offers a subsidiary's or merger partner's shares for its own on Schedule TO-I, filed on or after 1 January 2027, and any holder of fewer than 100 shares is taken in full.
- **The list:** each offer is written into `docs/evidence/ADR-582/offers.csv` before the day it would be bought, in the layout of ADR-581's list. The final ratio and date are added after the offer ends. An offer found too late is still added, with a note, and it counts. Leaving it out could favour the good ones.
- `backend/scripts/small_holder_offers.py` finds the offers. It should be run at least every two weeks, because an offer usually runs about four weeks.
- **Where it looks:** in the parents' offers and also in the registrations of the shares to be handed out. Medtronic's own document of September 2026 left out the words about small holders, and only the registration had them.

**Known already.** Eaton plans to exchange its Mobility business, which would then merge with Dana. The registration of 30 November 2026 takes holders of fewer than 100 shares in full. Eaton expects to finish in the first four months of 2027, and may still hand the shares to everyone instead. If it makes the offer in 2027, that is the first one here. Medtronic's offer came before 2027 and does not count.

## The test

- **One look,** when eight offers have ended, or at the end of 2033 with at least five. With fewer, there is no verdict.
- **It holds up** if the average gain an offer is above zero with a p-value of 0.05 or less, by ADR-581's code.
- An offer that is withdrawn counts as a purchase sold at the parent's close five trading days after the news.

**Chance of a pass.** In a simulation where the gain of an offer varies by 11 points, eight offers pass this often:

| Real average gain | Passes |
|---|---|
| 0 % | 5 % |
| 4 % | 24 % |
| 8 % | 58 % |
| 11 % | 81 % |

## Consequences

- No gate, threshold, schedule or paper book changes, and no order follows from any result.
- Nobody adds up the gains of new offers before the look.
- To reverse, do not take the look. The list stays.
