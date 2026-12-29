# ADR-546 — Three ideas that hold other countries' shares on top of US shares

- **Status** Accepted; frozen before any return of the ideas was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #459, on Joe's direction of 2026-12-25
- **Relates to** ADR-509, ADR-535, ADR-538

## Context

ADR-509 chose countries once a year from a yearly database, in place of US shares. Nothing there worked. It left out last year's winners, because some old series were yearly averages.
Kenneth French's library has clean monthly returns for 20 other countries since 1975. Index futures let an investor hold one country and owe another without selling US shares. This project has never tested that.

## The ideas

Each keeps 100 % of the money in US shares. On top it holds (+) or owes (−) other countries' shares. All positions together are worth 50 % of the money. The choice is made at a month's end for the next month.

| Idea | Position | Why it might work |
|---|---|---|
| `strong_countries` | holds the third of countries with the best 11 months before the newest one, and owes the worst third | News about a whole country reaches its share prices over many months (Asness, Liew and Stevens 1997). |
| `countries_in_trend` | holds each country that beat bills over 12 months, and owes the others | Investors follow rises and falls of a market for months (Moskowitz, Ooi and Pedersen 2012). |
| `us_leads` | holds all countries after a month in which US shares rose, and owes them after a fall | News from the US reaches other markets with a delay (Rapach, Strauss and Zhou 2013). |

Each has one setting.

## Options considered

1. Half of the money for all positions. Chosen, so that the risk on top stays well below that of the shares. I did not compute other sizes.
2. Move the US money itself into the strongest countries. That is ADR-509's form, and US shares then compete with countries one at a time.
3. Rank countries by book value, earnings or dividends, which the same files offer. Left alone: sorting on such figures stays closed here until ADR-454 has run.
4. Add emerging markets. Free data starts in 1989 and hides limits on owing shares.

## The data

- **Countries:** `F-F_International_Countries.zip`, value-weighted market returns in dollars with dividends. 14 countries at the start and 20 at the end. Malaysia is left out, because its returns stop in 2001.
- **US shares and bills:** the registered monthly French file. **`us_leads`** also uses the registered daily file.
- Other markets close hours before New York. **So `us_leads` leaves out the last US day of each month.** Without that, the test would count news that foreign prices could not yet hold.
- The files stay outside the public repository. The checksums are in `backend/scripts/countries_on_top.py`.

**What I have seen already.** ADR-509's results for old losers and dividends, and ADR-504's for winning companies abroad: none passed. I know from papers that momentum among countries was strong before 2000 and weaker since.
I have not computed any of these returns.

**Known flaws.**

- Futures did not exist for most of these countries before about 1990, so the first years could not have been traded this way.
- The papers' samples cover much of the first half. The second half is the fairer one, and I will report it.
- Many small markets cost more to trade than the test charges.
- The 20 countries are places that stayed open and rich.

## The test, run once from February 1976 to December 2025

- Costs: 0.1 % of each trade, and 0.2 % a year of the positions for rolling futures.
- The rule is ADR-535's, with the same code: each idea must earn more than the market and more for each unit of risk. It takes the larger p-value, adjusted for three ideas, which must be at or below
  0.05, and it must beat the market in both halves.
- A supported idea is not a lead. It would need real futures or fund prices and a test against the S&P 500 that counts every idea tried, now 183.
- I read the reviewer's notes in a separate step before the run.

A check on the real files counted countries and trades (2.2, 1.3 and 5.2 times the money a year). It printed no return.

## Consequences

- These country returns will not be used for another try on the same three causes, whatever the result.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
