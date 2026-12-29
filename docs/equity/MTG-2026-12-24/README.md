# MGIC (MTG): 2026-12-24

**View: wait for about $21 to $25; a strong mortgage insurer at a fair price.** At $26.63 (2026-12-24) the base case returns about 8.5 % a year for three years, against an assumed 8 % for the index.
If house prices fall and claims reach 3 % of the insured risk, the loss is about 9 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

MGIC insures lenders against default when a home buyer puts down less than 20 %. It is the largest of six such insurers by loans insured.

| | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Premiums, $M | 953 | 971 | 966 | 948 |
| Losses, $M | −21 | −15 | 49 | 99 |
| Net income, $M | 713 | 763 | 738 | 692 |
| Shares bought back, $M | 337 | 569 | 789 | 718 |

- **Total profit is slipping.** Profit per share still rose 3 % in the nine months to September, only because there are fewer shares.
- **Gains on old reserves are fading.** They were $212M in 2024 and about $115M in the last 12 months. Without them, net income would be about 13 % lower.
- **It pays out more than it earns:** about $850M in 12 months, through buybacks and dividends.
- **It can afford that for now.** Its insurer holds $5.8 billion, against about $3.0 billion required by Fannie Mae and Freddie Mac. That is the widest margin of the six.
- **More loans are in default:** 27,814 at the end of September, 8 % more than a year before. That is slower than at National MI, Enact or Essent.

## What happened in the last crash

Losses came to $11.8 billion in the five years from 2008 to 2012, about ten times a year's premiums. Diluted shares rose from 114M in 2008 to 312M in 2013, so holders at the time lost most of their stake.

Today lending standards are tighter, required capital is higher, and reinsurers carry 28 % of the risk. But $82.5 billion is insured, and the whole company is worth $5.3 billion.

## What sources outside the company say

- **Defaults are rising at every insurer.** Leaving out 2020 to 2022, the industry's default rate is the highest since early 2018 (Milliman, December 4).
- **House prices are barely rising.** The national index was 2.1 % higher in September than a year before.
- **A government order may end some insurance earlier.** On October 22 the president asked the housing regulator to consider a trial that cancels insurance once a home has gained enough value. It would cover only new loans. About half of MGIC's yearly loss of policies is already of that kind.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −2 % | +1 % | +3 % |
| Losses, share of premiums in the last year | 40 % | 21 % | about today's |
| Final margin after tax, before interest (58.4 % today) | 37.4 % | 51.5 % | 57.5 % |
| Exit multiple of that profit | 6 | 8 | 10 |
| Capital tied up by growth, $M | 0 | 135 | 200 |
| Value per share | $20 | $34 | $47 |
| **Return a year from $26.63** | **−9.3 %** | **+8.5 %** | **+20.8 %** |
| Highest price today that earns 10 % a year | $15 | $26 | $35 |

**The trend most likely to break the base case** is a fall in house prices with more people out of work:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Claims of 3 % of the insured risk | −8.7 % | $15 |
| Claims of 6 % of the insured risk | −25.9 % | $8 |
| Base business, exit multiple 6 | +1.4 % | $21 |

They are in `inputs-housing.json`, written before either file was run.

- **Base losses** double to about $200M a year, as gains on old reserves shrink to about $60M.
- **Claims** in the slump cases take off the part passed to reinsurers and normal losses, and add lost reinsurance refunds.
- **Profit is net income** plus interest on its debt, not operating cash. Insurers like this one put off tax by buying government bonds that pay no interest, which makes cash flow hard to compare. I took out the income on the parent's own cash, because that cash is counted separately.
- **Exit multiple:** the shares ended the last five years at 5 to 9 times earnings.
- **Cash** of $680M is the parent's at the end of September, less October's buybacks and November's dividend. The insurer paid the parent $350M more in November. I did not count it: it would add about $1.75 a share, but leaves the insurer with less.
- **Shares** are 200.3M, including staff awards. **Debt** is $650M at 5.25 %, due in 2028.

## Compared with its rivals

[National MI](../NMIH-2026-12-24/README.md) has the table of four companies. MGIC has the lowest losses and the most spare capital. National MI grows faster, costs slightly less and returns more in the base case. In a slump of the same size MGIC loses less, because it has more reinsurance and less debt for its size.

## What would change the view

**It becomes attractive if** the price is near $21, where even a multiple of 6 earns 10 %.

**The base case is broken if** any of these happens:
- losses pass 30 % of premiums for two quarters;
- national house prices fall from a year before;
- Fannie Mae and Freddie Mac raise the capital they require by a large amount.

**Next review:** February 2027, with full-year results.

## Limits

- The claim rates in the slump cases are my assumptions, not forecasts. The last crash was far worse than either.
- Spare capital inside the insurer is not counted as cash. The regulator can block large payments to the parent.

## Sources

SEC EDGAR, CIK 876437 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0000876437-26-000032; 10-Q: 0000876437-26-000033; 10-K: 0000876437-26-000010
- Milliman, "PMI market trends and highlights: 3Q 2026"; Executive Order 14438
- House prices: S&P Case-Shiller national index, from FRED (CSUSHPINSA). Share prices: Yahoo closes

## Second check

**One national price measure has now turned down.** The National Association of Realtors put the median price of an existing home at $409,400 in November, 0.1 % below a year before. "National house prices fall from a year before" is on my list of events that break the base case.

I do not count it as broken yet. The median moves with the mix of homes sold, and sales were 15 % lower than a year before. The Case-Shiller index follows the same homes over time, and it was still 2.1 % higher in September. If that index falls too, use the housing slump returns in place of the base case.

Source: National Association of Realtors figures for November 2026, as reported in the press. No input changed.
