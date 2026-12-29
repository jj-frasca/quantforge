# ADR-579 — Parking cash in blank-cheque companies below their trust value

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #462, on Joe's direction of 2026-12-25
- **Relates to** ADR-574 and ADR-576 (small, nearly riskless gains), FINDING-572 (the price source)

## Context

A blank-cheque company (SPAC) sells shares for about $10 and puts the money in a trust account of Treasury bills. It then has about two years to find a business to buy. Before any purchase or extension, each holder may hand the share back for its part of the trust. If no business is found, everyone is paid.

So a share bought below its trust value earns the bills' interest plus the discount, if the holder always asks for the money. Someone who holds S&P 500 futures must keep the cash somewhere. Keeping it in such shares instead of bills would add the discount to the return of the S&P 500.

## The idea

`spac_cash` keeps the cash behind S&P 500 futures in these shares.

- **Trust value today:** the amount a share had in the trust at the start, raised by the growth of the trust in the reports filed so far, and by bill interest since the last report. For US companies interest counts after 21 % tax.
- **Buy** when the last close of a month is 1 to 10 % below that value, at the first close of the next month, if it is still in that range. A price more than 10 % below is taken for an error.
- **Hold** at most 40 companies, the cheapest first, in equal parts of at most 5 %. The rest is in bills.
- **Sell** at the first close of the month after a month-end price at or above the trust value.
- **Otherwise take the money** at the first chance. The payment is booked at the end of the quarter, at the value of the last report before it.

## Options considered

1. Buy cheap shares and always take the money. Chosen: the gain does not depend on what the company buys.
2. Buy units at the first sale and keep the warrants. Published returns were high, but small investors rarely get units at that price.
3. Hold through the merger. Such shares have done badly on average, and it is a different idea.

## The data

- **Companies:** 1,371 with SEC industry code 6770 at the time and at least $15 million in trust. 1,055 have a usable price and trust value. 248 have no price, 38 no price while the trust existed, and 30 no clear value.
- **Trust values:** the starting amount comes from the text of each company's first report, and its growth from the reported trust totals. In 32 of 75 filings drawn at random I found the amount paid. My value was 0.2 % lower in the middle case, and between 2.7 % lower and 1.4 % higher.
- **First chance:** the first quarter in which the trust fell by 15 % or more, or disappeared. No purchase or price counts from 10 days before the vote, merger or delisting in that quarter. In 11 cases I found no such event. They are sold at the last close.
- **Prices:** closes in the SEC's failed-delivery files up to June 2026, which include companies that no longer exist.
- **Bills:** Kenneth French's monthly file, by its registered checksum.

**What I have seen already.** I counted cheap companies by year, without any return: about 5 a month in 2014-2017, 15 to 20 in 2018-2020, over 200 in 2021-2022, 7 to 15 in 2023-2025, and 50 in 2026. From general reading I know that funds holding such shares earned a little more than bills in 2022-2025, and that prices jumped above the trust value in early 2021.

**Known flaws.**

- The files show a share only on days with failed deliveries. Those days may be unusual, and a month without one keeps the old price. That makes the account look calmer than it was.
- These shares trade little. A large account could not buy 40 of them at the close.
- Some brokers charge a fixed fee for each request to be paid. That matters for a small account.

## The test, run once from January 2014 to June 2026

- **Costs:** 0.2 % for each purchase and each sale, 0.1 % for each payment, and 0.3 % a year for holding futures instead of the index.
- **The gain** is the account's return over bills, after costs. The S&P 500 futures add the same return to both sides and drop out.
- **Supported** if the average month is above zero with a p-value of 0.05 or less, and above zero in both halves.
- **A lead** only if the p-value is also below 0.05 / 224, for all ideas tried, and the gain is at least 0.5 points a year.
- **What to expect:** about even odds of support, and 0 to 1.5 points a year.
- **Rehearsal:** four runs of the same program on random prices lost 0.9 to 1.1 points a year, as they should after costs. None was supported.
- The reviewer's notes will be read in a separate step before the run.

## Consequences

- I will not try other discounts, numbers of companies or selling rules on these data.
- To reverse: delete the module, the script and the tables. Nothing else uses them.
