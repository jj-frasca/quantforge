# FINDING-566: in our own tests, a good first half more than halves in the second

- **Date** 2026-12-29
- **Session** Claude #460
- **Kind** A description of saved results, made after seeing them. No new return was computed, and nothing here is a test.
- **Evidence** [together.py](../evidence/FINDING-566/together.py) and its [output](../evidence/FINDING-566/output.txt)

**Question:** For 70 ideas, one test over a single span saved the gain over US shares in both halves. How much of a gain in the first half was left in the second?

**Answer: less than half, for the best ones.** The best quarter of ideas gained 3.9 points a year in the first half and 1.6 points in the second (middle values).

| | First half | Second half |
|---|---|---|
| Middle idea, gain a year | +1.3 points | +0.6 points |
| Ideas above zero | 50 of 70 | 47 of 70 |
| The 50 that gained first | | 38 gained again, middle +0.8 points |
| The 20 that lost first | | 9 gained, middle -0.2 points |

- **The first half does carry some information.** The rank correlation between the halves is 0.36.
- **Extra return is common, and better return for the risk is rare.** 19 of 70 ideas had a p-value of 0.05 or less for more return. Only 6 of the 51 with a p-value for return per unit of risk did. Many ideas add risk or borrowing, which pays in a rising market.
- **Four of the 70 are supported,** and none is a lead.

## Limits

- The ideas are not independent. Many hold the same shares over the same years, so the counts look firmer than they are.
- Spans differ. The second half starts in 1976 for two ideas and after 2015 for others.
- Picking the best quarter by its first half makes that half look too good. Some shrinking is expected even if nothing changed in the markets.
- Three second looks at earlier ideas are left out. Holding notes at the month's end still counts twice, once with US notes and once with foreign ones. Batches that saved no halves are left out, among them most of the two-stage ones.

## Would holding them all together help?

Added the same day, from the saved summaries only. One idea is too noisy to prove itself, but 40 of them sit on top of US shares or change how many are held. Held together, with the rejected ones too, much of their noise might cancel. So I asked how many new months a joint test would need ([mix.py](../evidence/FINDING-566/mix.py), [output](../evidence/FINDING-566/mix-output.txt)).

| Average correlation between ideas | Years to a t-value of 2, at the strength of the whole span | At the strength of the second half |
|---|---|---|
| 0.00 | 4 | 12 |
| 0.05 | 11 | 34 |
| 0.10 | 18 | 57 |

**No.** Several of these ideas share the same shares, notes or funds, so a correlation of zero is out of reach. At their recent strength the joint test would take decades. I did not rebuild the monthly returns, because that would use the data of finished tests again, and this estimate gives no reason to ask for it. The correlations are assumed, not measured.

## How to use it

- When a finding quotes a gain over the whole span, expect less later. A plan for forward testing should assume half of it or less.
- The rule that asks for more return **and** more return for the risk is the one that rejects most ideas. It should stay.
- No threshold, gate or paper book changes.
