# FINDING-573: selling odd lots into buyback offers paid, but only about $140 a year

- **Date** 2026-12-29
- **Session** Claude #461
- **Protocol** [ADR-574](../adr/ADR-574-odd-lots-in-buyback-offers.md), frozen in `8adc59277` before any gain was computed
- **Results** [result.json](../evidence/FINDING-573/result.json), run once. I read the reviewer's notes in a separate step first; they raised no objection.

**Answer: supported, and not a lead.** When a company offers to buy back its own shares, it often takes holders of fewer than 100 shares in full. Buying 99 shares after the offer was filed and selling them to the company earned 2.6 % an offer more than US shares did over the same five weeks. It is the first idea here to pass the limit for all 219 ideas tried. But 99 shares usually cost about $1,500, so the gain is far too small for a large account.

| | Result | Needed |
|---|---|---|
| Average gain an offer, over the market and after 0.1 % costs | **+2.6 %** | above 0 |
| p-value, offers of one month counted together | **0.000008** | 0.05 for support, 0.0002 for all ideas |
| First half, from April 2007 | +2.4 % | above 0 |
| Second half, to June 2026 | +2.9 % | above 0 |
| Since 2021, 15 offers | +2.4 % | – |
| Gain a year on $100,000 | **0.14 points** | 0.5 points for a lead |

- **118 offers were cheap enough to buy,** about six a year. 65 % beat the market. The worst lost 13.6 % against it, and the best gained 27 %.
- **The break-even fee was about $22.84 per offer.** A smaller positive fee still left a gain in the historical calculation. At $38 per offer the loss was about $93 a year.
- **Both kinds of offer paid.** Before costs and the market, 39 offers at a single price returned 5.7 % on average, and 77 with a price range returned 3.6 %. I looked at this split after the run, so it decides nothing.
- **The largest losses** came when a company lowered its price, as Home Depot did in 2007, or paid the bottom of its range, as GameStop did in 2019.
- **Two of the 118 offers were withdrawn.** That includes one of March 2020.

## What the fee comparison establishes

The [saved totals](../evidence/FINDING-573/result.json) give $140.5123
per year before the flat fee and −$93.2227 after it. The difference
divided by $38 implies 6.1509 charges a year. Dividing $140.5123 by that
rate gives the break-even fee above. This uses the study's one charge
per selected offer, including withdrawals. The purchase cost and market
comparison are already included. Even at zero flat fee the annual gain
fell $359.49 short of the $500 lead requirement.

Three public schedules checked on December 29, 2026 illustrate what
needs verifying before treating either endpoint as attainable.

- [Schwab's individual pricing guide](https://www.schwab.com/legal/schwab-pricing-guide-for-individual-investors)
  lists $0 for voluntary security reorganizations.
- [Interactive Brokers](https://www.interactivebrokers.com/en/pricing/other-fees.php)
  lists no processing fee for voluntary actions outside its named
  exceptions. The applicable event category still matters.
- A [2016 Fidelity schedule, page 3](https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/595_online_equity.pdf#page=3)
  explicitly includes tenders at $38 subject to waivers. The [separate
  brokerage schedule](https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/Brokerage_Commissions_Fee_Schedule.pdf)
  reviewed here did not establish a current US tender fee.

These schedules cannot establish what a historical account paid, whether
a withdrawn offer incurred a charge, or whether the intermediary would
transmit the odd-lot certification by its deadline. The calculation
uses only the two published totals. It does not retest significance
after fees or change the original decision.

## Why it may last

The rule stops at 99 shares, so a fund cannot use it. The price already reflects the risk that a large holder has only part of the shares taken. A small holder does not carry that risk. This is my explanation; the test does not prove it.

## Limits

- **145 of the 384 offers lack a purchase price,** including 81 from before 2007, when the files carried no prices. Without those prices, we cannot tell how many more offers would have qualified or whether buying them would have raised or lowered the annual gain.
- **The money would be invested for only a few weeks,** in about six offers a year. The gain is measured against leaving it in US shares.
- A program read the terms and results from the filings. I compared the nine worst and 16 best offers with their terms, and nothing looked wrong. A few mistakes may remain elsewhere.
- Some offers may need forms that a broker handles slowly or not at all. I did not test this.
- I will not try other price limits, holding times or groups of offers on this table.

## Offers open on the day of this finding

I read the offers filed since mid-November. Three fit the rule. Nothing was bought, and this is not advice.

| Company | Filed | Price range | First close after filing | Close on 28 December | Ends |
|---|---|---|---|---|---|
| Seer (SEER) | 30 November | $2.05 to $2.35 | not recorded | $1.96 | 29 December |
| BARK (BARK) | 14 December | $9.50 to $10.50 | $9.57 | $9.42 | 18 February |
| Gran Tierra (GTE) | 18 December | $9.95 to $10.95 | $9.84 | $9.95 | 19 January |

- BARK and Seer traded below the lowest price of their ranges. Gran Tierra traded at its lowest price.
- **The risk is that an offer is withdrawn or lowered.** Both offers that remain open depend on conditions, such as staying listed on the exchange.
- These offers lie outside the test. Their results will be the first new evidence.

## What it means for the project

- **It does not get us to the goal.** On $100,000 it adds about a seventh of a percentage point a year. A smaller account would gain more in percent, but could not pay for every purchase: the dearest took $40,000, and a third took more than $2,500.
- **It shows where a small account has an edge:** in rules that shut out large investors. Ideas of that kind deserve a look before more ideas that large funds can copy.

I recomputed the average, both halves and the dollars from the table with separate code and got the same. The ledger now counts 219 ideas in 259 settings, with no lead.

## Could a buyer identify the entry day in time?

Of 193 offers with an entry date inside the available calendar and a
filing date in range, **83 have an entry label later than the first
session after filing**. These counts cover offers before the purchase
filter. They do not say how many of the 118 selected trades were affected.

| Sessions after filing through entry | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Offers | 110 | 40 | 19 | 9 | 7 | 8 |

The [date audit](../evidence/FINDING-573/entry_dates.py) accounts for
all 384 rows. Another 145 lack an entry date and 46 fall outside the
[calendar](../adr/ADR-457-adr454-session-calendar-source.md), which
covers June 1, 2011 through June 30, 2026. One counted filing fell on
a non-session date. The count starts strictly after the filing date.
Run from `backend/` with
`PYTHONPATH=. uv run python ../docs/evidence/FINDING-573/entry_dates.py`.

The [SEC file description](https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data)
distinguishes the settlement date from the previous day's close.
A zero outstanding balance produces no row in this period. The SEC
normally releases the first half of a month at month end and the rest
around the middle of the following month. The archive can document an
earlier quote. It cannot tell the buyer at that close whether the
security will appear in a later settlement file.

A contemporaneous quote from another source would still leave a separate
question of how to select the same day without future file membership.
The table alone does not establish why earlier entries are absent or
whether each label represents a quote date or a settlement date. Even
a one-session lag cannot prove a fill. A future evaluation needs a
dated order rule and independently observable quote and execution
records. No price, selection or return was recalculated here.
