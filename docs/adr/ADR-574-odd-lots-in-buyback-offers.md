# ADR-574 — Selling fewer than 100 shares into a company's own offer

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #461, on Joe's direction of 2026-12-25
- **Relates to** ADR-499 (how ideas are counted), FINDING-572 (the price source)

## Context

A company sometimes offers to buy back a fixed amount of its own shares, usually above the market price. When too many shares are offered, it takes only a part of each holder's. Many offers make one exception: whoever owns fewer than 100 shares and offers them all is taken in full.

So a small holder knows that every share will be sold. A large investor cannot use this, because the exception ends at 99 shares. That is why a gain could last. It is also why it can never be large.

One study finds that buying before such offers stopped paying after 2000. I have read only its summary, and it does not cover the exception for small holders.

## The idea

`odd_lots` buys 99 shares at the first known close, one to six trading days after an offer is filed, and offers them all.

- **When to buy:** at or below the middle of the company's price range, or below its single price. In a range, the holders' own bids set the final price, and we take whatever it is.
- **What we get:** the final price. If the company withdraws, we sell at the first known close within ten trading days. If there is none, we use the last price stated in the offer.
- **The gain** is after 0.1 % for the purchase and after the return of US shares over the same days. Dividends in between are ignored.

## Options considered

1. Buy up to the middle of the range. Chosen: the final price can be anywhere in the range.
2. Buy only below the lowest price. Safer, but such prices are rare.
3. Sell in the market when the price rises above the offer. It needs prices for the last day, which are often missing.

## The data

- **Offers:** the SEC's public records from 2004 to June 2026, all company offers (Schedule TO-I) that mention odd lots. I kept those that give them priority, for common shares or American depositary shares on a US exchange, paid in US dollars. Terms and results come from the filings.
- **Prices:** the closes in the SEC's failed-delivery files. They include companies that no longer exist. The files carry prices only from 2007.
- **Market:** Kenneth French's daily file, by its registered checksum.
- The table is in `docs/evidence/ADR-574/offers.csv`: 384 offers, 239 with a close, 118 of them cheap enough to buy.

**What I have seen already.** The offers' terms and final prices, which I collected after writing down the rule. I also know some large offers from the news. I have computed no gain.

**Known flaws.**

- **145 offers have no close,** mostly those before 2007 and smaller companies. A close is more likely where trading is heavy.
- A program read the terms and results. I checked the doubtful ones by hand, and a sample of 24 others, where I found and fixed one kind of error. Some may remain.
- Four offers were left out because I found no result.
- Four offers give the exception only to people who owned the shares before the offer. None of them has a close, so none is bought.
- Some brokers charge about $38 for each offer. A purchase of $2,000 cannot carry that.

## The test, run once

- **Supported** if the average gain is above zero with a p-value of 0.05 or less, and above zero in both halves of the offers. Offers of the same month count as one group.
- **A lead** only if the p-value is also below 0.05 / 219, for all ideas tried, and the gains add 0.5 points a year to an account of $100,000.
- **What to expect:** I put the chance of support at about one in two, and of a lead at almost none. Six purchases a year would each have to earn about $80.
- The reviewer's notes will be read in a separate step before the run.

## Consequences

- I will not try other price limits, holding times or groups of offers on this table.
- Even a supported idea adds little to a large account. It would show whether a rule that shuts out large investors leaves something for a small one.
- To reverse: delete the module, the script and the table. Nothing else uses them.
