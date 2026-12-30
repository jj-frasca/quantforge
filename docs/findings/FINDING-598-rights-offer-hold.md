# FINDING-598: the rights-offer study is on hold and was never run

- **Date** 2026-12-30
- **Session** Claude #464
- **Applies to** [ADR-586](../adr/ADR-586-after-the-rights-offer.md), frozen in `82b05fbd601b82afd4f2c39e480af3c1758aa0f5`
- **Status** HOLD, NOT RUN. The director approved this note on 2026-12-30 at 05:20 UTC. The frozen files are unchanged.

ADR-586 says "Accepted; frozen". Read that together with this note: nobody may run it. It has no result, and the idea ledger does not count it.

## The measure is wrong

ADR-586 takes the change in price divided by asset value as the holder's gain. It says a payment lowers both alike and so cancels. A payment lowers both by the same number of dollars, not by the same share.

| | Price | Asset value | Ratio |
|---|---|---|---|
| Before a $1 payment | $8 | $10 | 0.80 |
| After it | $7 | $9 | 0.78 |

The holder has $7 and $1 in cash, so nothing was lost. The measure would still show a loss of 2.8 %. A correct study needs total returns, with payments, for both the fund and its assets.

## The statement about what had been seen is wrong

ADR-586 says no price after any of these offers had been seen. Before the freeze, the author had printed the discount on the purchase day for 14 offers, which is 15 trading days after the offer ends. The author had also checked asset values for jumps during the holding period. The session record says that no gain and no later price ratio was shown.

## Other open problems

- The offer ends come from the first prospectus. Extensions and the final close were not checked.
- 24 offers of funds without a price today are missing, and 22 more lack a price or an asset value on one of the two days. What remains leans towards survivors.
- Share mergers can put the price and the asset value on different bases.
- The right to use the price source for this study has not been established.

## What follows

The downloaded table stays closed. It will not be run, repaired or used for another version of the idea. Only a new forward study could take it up again. That would need checked total returns, final offer dates, every fund including those that disappear, and the director's written clearance before any data is fetched.
