# ADR-581 — Exchanging fewer than 100 shares in split-off offers

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #462, on Joe's direction of 2026-12-25
- **Relates to** ADR-574 (the same exception in companies' offers for their own shares), ADR-575 (spin-offs)

## Context

Sometimes a parent company does not hand out a subsidiary's shares to everyone. It offers them in exchange for its own shares instead. To attract enough holders it gives more than a dollar of new shares for each dollar of its own, often about 1.08.

So many holders accept that most are cut back, often to 5 to 30 % of what they offered. But holders of fewer than 100 shares who offer all of them are taken in full. A large investor cannot use that rule. ADR-574 left these offers out, because they pay in shares and not in cash.

## The idea

`split_offs` takes part in every such offer with 99 shares.

- **Buy** 99 shares of the parent at the close six trading days before the offer ends, by the schedule known then. That leaves time for delivery. There is no other condition.
- **Offer** them all, and wait if the offer is extended.
- **Sell** the new shares at the close five trading days after the end. If that close is missing, take the first one in the five days after.

The rule was written before I collected any price. Its SHA-256 is `bc61d319215d27d92acda691de4bce85cc7b96a86bb4fc631d27e4bd5a616d4a`.

## Options considered

1. Always take part. Chosen: it needs no judgement.
2. Take part only when the stated maximum does not cut the discount. That is wiser in practice, and holders can see it before the end. It would add a choice to a small sample.
3. Sell the new shares short at the same time, to remove their swings. Many small accounts cannot do that.

## The data

- **Offers:** 26 split-off offers from March 2007 to November 2025, found with the SEC's text search. The final ratio and the dates come from each offer's filings. All mention the exception for small holders. The list is in `docs/evidence/ADR-581/offers.csv`.
- **Left out:** Viacom–Blockbuster in 2004 and McDonald's–Chipotle in 2006. I have no closes for the shares that were handed out.
- **Prices:** Yahoo's closes, with later splits undone, and the SEC's failed-delivery files for the companies that no longer exist. Where both have a close, they agree within 0.5 % on all but one of 661 days. The table stays outside the public repository, by checksum.
- **Market:** Kenneth French's daily file, by its registered checksum.

**What I have seen already.** The terms, which promise a gain by design. The press has long described these offers as good for small holders, so I expect a gain. While reading the filings I saw a few of the averages used to set the ratios. I have computed no gain.

**Known flaws.**

- **Few offers.** One or two a year.
- **Ordinary swings.** The holder carries one company's risk for about 11 trading days, and another's for the last few.
- I may have missed an offer, most likely an unusual one.
- Brokers need the order some days before the end. A few do not offer the choice at all.
- Taxes are left out.

## The test, run once

- **Costs:** 0.1 % of the purchase, 0.1 % of the sale and $38 for each offer.
- **The gain** is after costs, and after the return of US shares on the same money and days.
- **Supported** if the average gain an offer is above zero with a p-value of 0.05 or less, and above zero in both halves. Offers sold in the same month count as one group.
- **A lead** only if the p-value is also below 0.05 / 226, for all ideas tried, and the gains add 0.5 points a year to an account of $100,000.
- **What to expect:** I put the chance of support at about four in five, and of a lead at about one in five. The money is the limit: one or two offers a year on 99 shares give a few hundred dollars each.
- **Rehearsal:** four runs of the same program on random prices lost 0.3 to 3.6 % an offer. None was supported.
- The reviewer's notes will be read in a separate step before the run.

## Consequences

- I will not try other buying days, selling days or conditions on these offers.
- To reverse: delete the module, the script and the list. Nothing else uses them.
