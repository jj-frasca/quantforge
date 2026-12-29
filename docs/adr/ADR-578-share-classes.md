# ADR-578 — Holding the cheaper of a company's two share classes

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #461, on Joe's direction of 2026-12-25
- **Relates to** ADR-574 (gains that large investors leave alone)

## Context

Some companies have two listed classes of shares, such as Alphabet and Lennar. Both have the same or nearly the same claim on profits. They differ in votes. Even so, the gap between their prices moves from day to day.

A study by Schultz and Shive from 2010 found that simple trades on such gaps earned more than their costs. I have read only its summary. I found no later test.

The test compares two classes of the same company, so news about the company mostly cancels out. That makes it far more precise than a comparison with the market.

## The idea

`cheaper_class` looks at each pair at each month-end.

- **Signal:** the price gap of the last five trading days, against its average over the last 252.
- **Rule:** if one class is more than 1 % dearer than usual, hold the other. Otherwise keep the class already held. Before the first signal, hold half in each.
- **Trade:** at the close two trading days later, so that one odd closing price cannot make the gain.
- **Thin trading:** a pair counts only while its less traded class trades at least $250,000 on a normal day.

## Options considered

1. Hold one of the two. Chosen: it needs no borrowed shares.
2. Buy the cheap class and sell the dear one short. The gain would be twice as large, but borrowing the shares costs money I cannot measure.
3. Hold the class with the lower price, whatever is usual. In many pairs one class is dearer for years, because of its votes or its easier trading.

## The data

- **Prices:** Yahoo's daily closes and total returns, to June 2026. They stay outside the public repository, by checksum.
- **Pairs:** 20 count at some time, from about four in 2006 to 18 in 2026. They include Alphabet, Berkshire Hathaway, Lennar, HEICO, Brown-Forman, Fox, News Corp, Under Armour, Zillow and several Liberty companies.

**What I have seen already.** The days on which a gap jumped by more than 8 %, while I looked for wrong prices. That and a comparison of dividends changed five things before any gain was computed:

- Urban One is left out. I saw its huge gap close from 2020 on, which would have helped the idea.
- Brown-Forman counts as two pairs, before and after February 2018, because Yahoo's split factor breaks there.
- Yahoo misses Brown-Forman's special dividend of $4 in December 2012 for one class. The company's SEC notice says that both classes got it, so I added it.
- One wrong price of Liberty Latin America is removed.
- Alphabet starts in April 2014, when its second class was first listed.

**Known flaws.**

- **Pairs that no longer exist are missing,** such as Discovery, Viacom, Hubbell and Lions Gate. When two classes merge into one, the gap closes, so the result could be too low or too high.
- Yahoo gives no usable prices for the second class of Liberty Broadband and Clearway.
- Some pairs differ a little in dividends. The total returns count them.
- For Berkshire Hathaway, one A share costs several hundred thousand dollars. A small account could hold only the B shares.
- Switching can bring taxes forward. Taxes are left out here, as in every other test.

## The test, run once from January 2006 to June 2026

- **Costs:** 0.5 % of a full switch, or 1 % if the less traded class trades below $2 million a day.
- **The gain** is the return of the class held, less costs, over half in each class without costs. Each month counts the average of all pairs.
- **Supported** if the average month is above zero with a p-value of 0.05 or less, and above zero in both halves.
- **A lead** only if the p-value is also below 0.05 / 223, for all ideas tried, and the gain is at least 0.5 points a year on an account with 2 % in each pair.
- **What to expect:** I put the chance of support at about four in ten, and of a lead at one in twenty. Most of these gaps are below 2 %, close to the costs.
- The reviewer's notes will be read in a separate step before the run.

A supported result would improve on holding both classes. It says nothing about whether these companies beat the S&P 500.

## Consequences

- I will not try other limits, windows, trading days or groups of pairs on these prices.
- To reverse: delete the module and the script. Nothing else uses them.
