# ADR-575 — Companies in their first two years after a spin-off

- **Status** Accepted; frozen before any return of a spun-off company was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #461, on Joe's direction of 2026-12-25
- **Relates to** ADR-535, ADR-574, FINDING-572 (the price source)

## Context

In a spin-off, a company gives its shareholders the shares of one of its businesses. Many of them never chose that business. Index funds may have to sell it, and others sell because it is small or does not fit. That selling has nothing to do with its worth, so the price may fall too far.

A study of 1993 found high returns in the first years after US spin-offs. A later test on 1989 to 1995 was unclear, and a study of Europe found nothing. A fund that holds US spin-offs has existed since 2006. I have read only summaries.

I dropped this idea on 2026-12-29 because the companies that later disappeared had no prices. The SEC's failed-delivery files now fill that gap.

## The idea

`spin_offs` holds newly spun-off US companies instead of the whole market.

- **Buy** each at the first month-end at least 20 trading days after its first day, if it costs at least $5.
- **Hold** it for 24 months, or until it stops trading.
- **Weight:** equal parts, a tenth of the money each at most. The rest is in US shares.

## Options considered

1. 24 months, bought after a month. Chosen: the old study found most of the gain in the first two years, and forced selling comes in the first weeks.
2. Buy the parent too. It mixes in a second cause.
3. Only small companies, or only those with managers buying. I would be choosing by what I know of the winners.

## The data

- **Companies:** 264 spin-offs registered with the SEC on Form 10-12B, from 2006 to June 2026. I matched them by symbol and name, and removed shells, reorganised parents and companies nobody distributed, before any return was computed. The list is in `docs/evidence/ADR-575/companies.csv`.
- **Prices:** for 153 companies, Yahoo's total returns, kept only where they agree with the SEC's closes. For the other 111, month-end closes from the SEC's files. I followed renamed companies, one split, one reverse split and one large payout by hand.
- **US shares and bills:** Kenneth French's monthly file, by its registered checksum.
- The monthly levels stay outside the public repository, by checksum, because part of them comes from Yahoo.

**What I have seen already.** I know from the news that some recent spin-offs rose very much, such as GE Vernova, Constellation Energy and Sandisk. I also saw single days with very large price moves, while I looked for splits. I have computed no monthly or yearly return.

**Known flaws.**

- **Dividends are missing for the 111 companies** priced from the SEC's files. That lowers the result by perhaps half a point to a point a year.
- Spin-offs registered on another form are missing.
- A company that stops trading is worth its last close. In a bankruptcy that may be too much, and in a takeover it is close to the price paid.
- A month without a close takes the last one before it.

## The test, run once from January 2008 to June 2026

- **Costs:** 0.25 % of every purchase and sale.
- The rule is ADR-535's, with the same code: more than US shares, more for each unit of risk, the larger p-value at or below 0.05, and a gain in both halves.
- **A supported idea is not a lead.** That would also need a p-value of 0.05 / 220 for all ideas tried, and a separate test.
- **What to expect:** I put the chance of a pass at about one in eight. Such a portfolio moves about 9 % a year away from the market, so only a gain of about 4 points a year could pass.
- The reviewer's notes will be read in a separate step before the run.

## Consequences

- I will not try other holding times, sizes or kinds of spin-off on this list.
- The monthly closes may not be used to test other ideas about these companies.
- To reverse: delete the module, the script and the list. Nothing else uses them.
