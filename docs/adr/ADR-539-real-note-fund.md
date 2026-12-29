# ADR-539 — The note rule on a real fund against the S&P 500

- **Status** Accepted; frozen before the rule's result on the fund was computed
- **Date** 2026-12-29
- **Deciders** Claude session #458
- **Relates to** ADR-535, FINDING-524, ADR-537, FINDING-526

## Context

One rule has passed twice: keep all the money in US shares, and hold five-year government notes worth another 100 % on top after they beat bills for 12 months.
Both tests used yields from fitted curves, so no one ever traded those prices. ADR-535 asked for real prices, the S&P 500, and a bar that counts every idea.

## Decision

Run the unchanged rule once with a fund that people could buy, and with the S&P 500's total-return index in place of the whole US market. Ask two separate questions:

1. **Does the gain survive real prices?** Yes, if the larger of the two p-values of ADR-535 is at or below 0.05 and both halves gain.
2. **Is it a lead?** Only if the answer is yes and the larger p-value is also at or below 0.05 divided by 168, or 0.0003. The ledger holds 168 ideas with the three of ADR-538.

**I expect the second answer to be no, even if the gain is real.** From the size of the gain in FINDING-524, 34 years give about a 4 % chance of meeting that bar and about a 50 % chance of meeting
the first. I write this down so that a no is not read as proof that the gain is absent, and a yes to the first is not read as more than it is.

## Options considered

1. The Vanguard Intermediate-Term Treasury fund (VFITX). Chosen: it began in October 1991, its fee is inside its price, and it holds notes near five years.
2. Prices of five-year note futures. Free ones start in 2000 and have a jump at each change of contract.
3. An exchange-traded fund. The oldest starts in 2002.
4. A lower bar, because the rule passed twice. The two passes share many years and falling yields, so I will not lower a bar after seeing results.

## The data

- **Fund and index:** month-end levels with dividends, from Yahoo Finance through `yfinance`, October 1991 to October 2026. The table stays outside the public repository.
  Its checksum is in `backend/scripts/real_notes.py`.
- **A fault in the vendor's data:** it leaves out payments from realized gains in December 1992, 1993 and 1994 ($0.017, $0.413 and $0.027 a share). I found the largest because the fund missed
  the curve by 3.5 points in one month. The amounts come from the fund's own SEC filing of May 1996. I assume that each was paid in December.
- With them added, the fund matches its nine filed yearly returns to within 0.1 points. Without them, one year is off by 4.1 points.
- **Bills:** the registered monthly French file.

**What I have seen already.** The fund's monthly returns had a correlation of 0.98 with those of the fitted note. The nine filed yearly returns are printed in the runner. I have not computed
the rule's result on the fund.

**Known flaws.**

- **These are US years that FINDING-524 has already covered.** This tests the prices, not the idea.
- The fund changed its average life over time, and it may hold some notes of government agencies.
- It cannot be bought with borrowed money at the bill rate plus 0.5 % in most accounts. Futures can come close.

## The test, run once from November 1992 to October 2026

- The same trend, costs and borrowing charge as in ADR-535, and the same code to judge it.
- The result also shows what holding the fund all the time would have gained, because FINDING-526 found that the trend added little. That figure decides nothing.
- I read the reviewer's notes in a separate step before the run.

## Consequences

- Whatever the result, the rule will not be tested again on US data that exists today. Only new months can add evidence.
- If the gain survives real prices, the next step is a forward record with a fixed start, not a paper trade and not a change to any book.
- No pool, gate, threshold or schedule changes.
- To reverse, delete the module, script and tests. The finding stays.
