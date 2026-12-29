# ADR-580 — Parking cash in companies that are being bought for cash

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #462, on Joe's direction of 2026-12-25
- **Relates to** ADR-542 (merger funds, not supported), ADR-579 (the same use of the cash), FINDING-572 (the price source)

## Context

When a company agrees to be bought for cash, its shares trade a little below the offer until the money arrives. The difference pays the holder for waiting and for the risk that the deal fails. Many funds and employees sell at once instead of bearing that risk.

ADR-542 tested two merger funds. They earned more than bills, but not clearly more for the risk, and their fees of 1 to 2 % a year were taken out first. Its plan said that building the trades deal by deal would need terms and prices of companies that no longer trade. The SEC's files now give both without charge.

## The idea

`cash_deals` keeps the cash behind S&P 500 futures in such shares.

- **Deals:** a US-listed company files its first merger proxy or its answer to a tender offer. The document names one cash price a share of at least $3, and no shares or later payments.
- **Buy** at the first close seen after the filing day, within 14 days, if the offer is 1 to 20 % above that close. Less does not pay for the costs. More looks like an error.
- **Hold** at most 40 deals, first come first served, in equal parts of at most 5 %. The rest is in bills.
- **End:** the money arrives when the shares are taken off the exchange. If the company reports that the agreement has ended, the shares are sold at the first close seen after that. After 12 months they are sold in any case.

## Options considered

1. Buy after the first merger document. Chosen: the terms are then public in one document, and deals that fail later are in the list from the start.
2. Buy on the day of the news. The spread is wider, but I would have to find the news for each deal, and deals that failed early would be easy to miss.
3. Deals paid in shares. They need short sales of the buyer.
4. Pick deals by size, industry or type of buyer. That would be choosing after reading about it.

## The data

- **Documents:** 4,566 first documents from the SEC's index, July 2009 to June 2026. A program read the cash price from the text of each. I read 40 of its answers, 26 of them with wide spreads, and all were right.
- **Used:** 1,311 deals have one clear cash price and a close within 14 days. 533 of them meet the limits of the rule.
- **Prices:** closes in the SEC's failed-delivery files, which include companies that no longer exist.
- **Payment:** the offer, unless the last close seen in the 30 days before the end differs from it by more than 3 %. Then the last close counts, so raised, cut and failed offers are included.
- **Bills and US shares:** Kenneth French's monthly file, by its registered checksum.

**What I have seen already.** The number of deals by kind of ending: of 1,311, 1,207 were taken off the exchange within a year and 104 were not. I know from the news how some large deals ended, such as Rite Aid, NXP and Twitter. ADR-542's result for merger funds. No gain of this rule or of any deal.

**Known flaws.**

- The files show a share only on days with failed deliveries. Deals without a row in the 14 days are missing, and a month without one keeps the old price.
- Paid deals can be worth less than the offer for foreign or taxed holders. Taxes are left out.
- Some deals with later payments or odd wording were dropped by the program.
- A company taken off the exchange for another reason is counted as paid, at the last close if one was seen in the last 30 days.

## The test, run once from October 2009 to June 2026

- **Costs:** 0.2 % for each purchase and each sale, 0.1 % for each payment, and 0.3 % a year for holding futures instead of the index.
- **The gain** is the account's return over bills, after costs. The S&P 500 futures add the same return to both sides and drop out.
- **Two p-values:** for the gain, and for the gain after taking out its common swings with US shares. The larger one counts, because deals fail more often when shares fall.
- **Supported** if it is 0.05 or less, and the gain without the common swings is above zero in both halves.
- **A lead** only if it is also below 0.05 / 225, for all ideas tried, and the gain is at least 0.5 points a year.
- **What to expect:** about one chance in two of support, and 0 to 2 points a year.
- **Rehearsal:** four runs of the same program on random prices lost 0.7 to 2.5 points a year. Costs explain part of that and chance the rest. None was supported.
- The reviewer's notes will be read in a separate step before the run.

## Consequences

- I will not try other spreads, waiting times or kinds of deal on these data.
- To reverse: delete the module, the script and the tables. Nothing else uses them.
