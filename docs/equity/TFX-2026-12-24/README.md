# Teleflex (TFX): 2026-12-24

**View: wait for about $118 to $154.** At $164.58 (2026-12-24) the base case returns about +7.5 % a year for three years, against an assumed 8 % for the index.
The price has risen about 30 % since late September, from near $127, so much of the good news is already in it.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Teleflex makes catheters, surgical clips and tools for heart procedures. It is selling over 40 % of its old business to focus on these.

| $M, kept businesses only | 2024 | 2025 | Jul–Sep 2025 | Jul–Sep 2026 |
|---|---|---|---|---|
| Revenue | 1,700 | 1,993 | 567 | 568 |
| Operating profit | 104 | 118 | −62 | 105 |

- **One sale is done, one is not.** It sold its contract manufacturing unit for $1.5B in August, about $1.25B after tax. Intersurgical is to pay about $530M for the breathing, anaesthesia and urology units. That will probably close in 2027. Germany cleared it on December 17 on condition that one product line is sold to someone else. The British competition regulator must decide by February 16.
- **It has used the money well so far.** It repaid $700M of loans and bought back $600M of shares this year at about $130 each.
- **The heart unit it bought from Biotronik in 2025 is struggling.** Sales of the Interventional unit rose only 0.2 % last quarter after adjustments. The other two units grew about 5 %.
- **Last quarter's profit was helped by $25M of tariff refunds.**
- **It has been a takeover target.** In the spring, press reports said two buyout firms were interested, and the activist Irenic asked for a sale. I found no live offer.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Growth of revenue a year | +2.5 % | +4.5 % | +6 % |
| Owner earnings margin (15.5 % today) | 15 % | 18.5 % | 20.5 % |
| Other claims, $M | 250 | 130 | 100 |
| Price ÷ owner earnings at the end | 13 | 17 | 19 |
| Value per share | $112 | $205 | $268 |
| **Return a year from $164.58** | **−12.1 %** | **+7.5 %** | **+17.7 %** |
| Highest price today that earns 10 % a year | $84 | $154 | $202 |

**The trend most likely to break the base case** is a bad handover. The newly bought heart products lose customers, and prices in China and Europe are cut. Growth slows to 1 % a year and the margin falls to 14 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Handover goes badly, exit multiple 13 | −15.6 % | $74 |
| Handover goes badly, exit multiple 17 | −7.2 % | $99 |
| Base business, exit multiple 13 | −1.6 % | $118 |

They are in `inputs-handover.json`, written before either file was run.

- **Today's 15.5 %** starts from the company's forecast of a 20 % adjusted operating margin. I take off the 2026 tariff refund, costs of reorganising and tax at 14 %.
- **The base case trusts two promises:** $50M a year of savings by mid-2028, and higher margins in 2027.
- **I count the last sale as done.** Cash of $674M is the $430M held in September, less $41M of shares bought since and $195M of tax owed, plus $480M from Intersurgical after costs.

## Compared with a similar company

| | Teleflex | [Merit Medical](../MMSI-2026-12-24/README.md) |
|---|---|---|
| Sales growth, last quarter, adjusted | +3 % | +9 % |
| Owner earnings margin today | 15.5 % | 14.2 % with the coils |
| Net debt after pending deals, $M | 958 | 1,039 |
| Price and net debt ÷ owner earnings | 21 | 24 |
| Base case return a year | +7.5 % | +10.5 % |
| Return if the handover goes badly | −16 % to −7 % | −13 % to −3 % |

**Merit grows faster and has less left to repair.** Teleflex has the larger gap between today's margin and what it says it can earn.

## What would change the view

**It becomes attractive if** the price is $154 or less. At $118 it earns 10 % even with an exit multiple of 13.

**The base case is broken if** any of these happens:
- the sale to Intersurgical fails or its price is cut;
- adjusted operating margin for 2027 is forecast below 20 %;
- sales of the Interventional unit fall for two more quarters.

**Next review:** late February 2027, with yearly results and the first forecast for 2027.

## Limits

- Its tax rate of about 11.5 % is unusually low. I use 14 %; at 20 % the base value would be about 7 % lower.
- Its yearly records before 2023 include the units being sold, so `margins.json` mixes two different companies.

## Sources

The 10-Q to September 30, 2026, the 10-K for 2025, the results release and call of November 5, and the British competition authority's [notice of December 16](https://assets.publishing.service.gov.uk/media/6b217008151adcdc01d0c84b/_Commencement_notice_Teleflex-Intersurgical_.pdf). On Germany: [MTR Legal](https://www.mtrlegal.com/magazin/en/intersurgical-teleflex-acquisition-subject-to-conditions/). On takeover interest: [The Middle Market](https://www.themiddlemarket.com/latest-news/cvc-capital-partners-gtcr-reportedly-explore-potential-takeover-of-teleflex).
