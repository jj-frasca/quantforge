# Verra Mobility (VRRM): 2026-12-24

**View: avoid; the shares are a bet on one contract.** At $1.66 (2026-12-24), down 93 % from their high, the base case still loses about 14 % a year for three years. An index is assumed to earn 8 %.
The debt is about four times the market value. In four of the six cases shareholders lose everything; in the bull case they triple their money.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Verra pays road tolls for rental cars and bills the drivers. It also runs speed, red-light and bus-lane cameras for cities, and sells parking software.

| $M | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Sales | 817 | 879 | 979 | 1,004 |
| Operating profit | 189 | 136 | 238 | 128 |
| Write-downs inside that profit | 0 | 97 | 0 | 104 |
| Operating cash | 206 | 224 | 256 | 252 |

- **Avis is leaving.** Avis said in May that it would end its contract. In July it signed for seven more years on much worse terms for Verra. Then it cut the number of cars sharply, and in October Verra ended the contract itself, from 30 January 2027.
- **Avis was a large part of the profit.** In May, Verra put the loss at $135M to $145M of yearly sales and $120M to $125M of yearly profit, before cost cuts. The toll business made $269M of segment profit in the last four quarters.
- **Hertz stayed, at a lower price.** It signed for five years on terms Verra calls materially less favorable. It may also move cars off the system.
- **Enterprise is next.** Its contract ends on 30 September 2027. Enterprise is asking for bids.
- **The city camera business is growing.** Its sales rose 12 % last quarter. New York City alone brings 24 % of all sales. New York pays slowly: $55.6M of work there was not yet billed in September.
- **The top managers have gone.** The chief executive left, and a new one started on 1 November 2026. The finance chief left on 4 November, and an interim one from a turnaround firm took over.
- **It owes $1,040M and has $137M in cash.** The notes of $350M fall due in April 2029 and the bank loan in October 2032. It says it meets all its loan terms.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Sales growth a year | −12 % | −4 % | −1 % |
| Final owner-earnings margin, before interest (about 12.5 % after Avis) | 7 % | 13.5 % | 16 % |
| Exit multiple of owner earnings, debt included | 6 | 7.5 | 9 |
| Taken off the cash, $M | 110 | 70 | 55 |
| Value per share | $0 | $1.06 | $4.92 |
| **Return a year from $1.66** | **−100 %** | **−13.9 %** | **+43.7 %** |
| Highest price today that earns 10 % a year | $0 | $0.80 | $3.70 |

**The trend most likely to break the base case** is that Enterprise leaves too:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Enterprise leaves too, exit multiple 6 | −100 % | $0 |
| Enterprise leaves too, exit multiple 7.5 | −100 % | $0 |
| Base business, exit multiple 6 | −100 % | $0 |

They are in `inputs-enterprise.json`, written before either file was run.

- **Owner earnings after Avis are about $125M before interest, my estimate.** I expect about $255M of profit before interest, tax and wear, then take off $75M of capital spending, about $40M of tax and $12M of share pay. After interest about $80M is left.
- **Small changes decide everything.** One more turn on the exit multiple adds about $0.80 a share, half of today's price.
- **Similar companies.** The base case ends with owner earnings about 4 % below today's estimate. In the past, 55 % of companies with a similar starting margin did at least that well ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)). Few of them owed this much.
- **Enterprise leaves too** means sales shrink 8 % a year and the margin falls to 9.5 %. Verra does not say how much Enterprise brings in, so this is a guess.
- **Taken off the cash, base $70M:** $38.7M of tax savings owed to former owners, and $31M for the shareholder lawsuit, job cuts and slow payment. `ledger.json` lists every item (ADR-512).
- **The tax estimate is cautious.** Verra pays former owners half of certain tax savings, about $5.4M a year for seven years. My $40M of tax makes no separate allowance for those savings, but I still take off the payments. So the value here may be a little low.

## Second check: capital spending may stay higher

Added December 26 without changing the cases above. The company expects to spend about $125M on equipment in 2026, mostly on installing cameras. My estimate for the years after Avis is $75M. The filings do not split upkeep from growth, so $75M is a guess.

- **Each extra $1M a year removes about $10.5M of final value:** three years of spending, plus 7.5 times the last year.
- **An extra $10M a year** cuts the base value from $1.06 to about $0.38 a share, a loss of about 39 % a year.
- **An extra $15.5M a year** leaves nothing for shareholders.

Cutting the camera work would save cash but also slow the city business, the part that is growing. The February forecast should show spending without Avis, sales lost and sales gained separately. The view stays: avoid.

## What would change the view

**It becomes worth another look if** Enterprise signs for several years, on terms that are published or that show in the results.

**The case gets worse if** either of these happens:
- Enterprise picks another supplier;
- Verra borrows on its $150M credit line to pay its bills.

**Next review:** late February 2027, with full-year results and the first forecast without Avis.

## Sources

Annual report of February 2026; announcements of May, July, August and October 2026; third-quarter report of October 2026.
