# Photronics (PLAB): 2026-12-23

**View: watch; the price has halved, but so has the cash left for owners.** At $19.05 (close of 2026-12-23) the base case returns about 12 % a year for three years, against an assumed 8 % for the index. It needs new American plants to fill up. If weak demand lasts, the shares return between −8 % and +5 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Photronics makes photomasks: glass plates that carry the patterns printed onto computer chips and screens. Its year ends in October.

| Year to October | 2024 | 2025 | 12 months to October 2026 |
|---|---|---|---|
| Revenue, $M | 867 | 849 | 871 |
| Operating profit, $M | 222 | 208 | 188 |
| Operating cash − capital spending, $M | 131 | 60 | 45 |
| Capital spending, $M | 131 | 188 | 258 |

- **The shares fell 23 % on December 9.** The company forecast an operating margin of 14 % to 18 % for this quarter, against 21 % in the last one. It says scarce memory chips are delaying new products that need masks. The shares were near $50 in April.
- **Spending is rising as profit falls.** It plans $300M to $350M this year, a record, for plants in Texas, Idaho, South Korea and Taiwan. It calls 15 % to 20 % of revenue normal, or about $150M.
- **Most of the cash is shared.** Of $640M in cash and investments, $529M sits in joint ventures of which it owns 50.01 %. Partners took 31 % of last year's net income.
- **China brings in about 27 % of revenue.** Two customers bring in 16 % and 13 %.
- **There is almost no debt.** It opened a $100M credit line in December. It bought no shares last year.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +4 % | +8 % |
| Final owner-earnings margin, after partners (7 % today) | 4 % | 9 % | 12 % |
| Exit multiple of owner earnings | 8 | 13 | 15 |
| Value per share | $10 | $27 | $42 |
| **Return a year from $19.05** | **−20.0 %** | **+12.1 %** | **+30.4 %** |
| Highest price today that earns 10 % a year | $7 | $20 | $32 |

**The trend most likely to break the base case** is weak demand for new chip designs, after the company has committed to record spending. Revenue is flat and the margin slips to 6 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Weak demand, exit multiple 10 | −7.6 % | $11 |
| Weak demand, exit multiple 13 | −2.4 % | $13 |
| Base business, exit multiple 10 | +5.4 % | $17 |

They are in `inputs-chips.json`, written before either file was run.

**Compared with history** ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)): 29 % of companies with similar margins did as well as this base case over three years, and 40 % did as badly as the stress case. The base case is therefore hopeful. For it: the margin was above the base level in 2022 to 2024. Against it: this quarter's forecast points down.

- **Starting margin** of 7 % is about $61M. Last year's operating cash was $302M. I took off $52M that came from changes in working capital, $150M of normal capital spending, $14M of stock pay, and 31 % for partners.
- **Extra spending** of $175M this year, above the normal $150M, is counted as a claim against value.
- **Cash** of $371M is the company's own $111M plus half of what the joint ventures hold. Taxes on bringing it home would lower that.
- **Compared with the past:** the five-year average margin is 12 %, or roughly 8 % after partners. The base case ends slightly above that. The 12 % is not comparable
  with the margins here, so I left the average out of `margins.json` and the shortlist's halfway test ([FINDING-416](../../findings/FINDING-416-margins-return-to-average.md)).
- **Base multiple** is 13, below the company's own multiple of 15 today, because this year's profit is low.
- **Shares** are 58.8M, including unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the price is under $17, or two quarters show rising revenue with an operating margin above 20 %.

**The base case is broken if** any of these happens:
- the operating margin stays below 16 % through October 2027;
- capital spending is above $200M again in the year to October 2028;
- the Texas plant adds little revenue by late 2027;
- a partner leaves a joint venture, or China favours local mask makers.

**Next review:** results for the January quarter in late February 2027.

## Limits

- One point of margin changes the value by about $2.50 a share.
- **How much spending is normal is the main question.** At 20 % of revenue instead of 17 %, little is left for owners.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I read the latest quarterly and annual reports again on 2026-12-24. No input changed.

- **The ventures' cash decides whether this is cheap.** I count half of the $529M they hold. If Photronics cannot use any of it, the base case returns
  5.5 % a year, not 12.1 %, and the weakest stress case −17.7 %, not −7.6 %. At half of my figure they return 9.0 % and −12.3 %. Either way it would
  not be on the shortlist. The list goes by the published figures.
- **Neither partner in the Chinese venture can sell out soon.** A partner may sell its share to the other at book value only after its stake has been below 20 % for
  more than six months. DNP holds 49.99 %. An earlier version of this page did not say how narrow that right is.
- **A wrong company number is fixed** in the sources below. The figures always came from the right company.
- **Taxes are normal.** Photronics paid $52M last year and was charged $45M.

## Sources

[Report on the December fall](https://primexbt.com/news/photronics-shares-drop-as-much-as-22-on-weak-first-quarter-guidance/).

SEC EDGAR, CIK 810136 (`facts.json` holds annual figures with accession numbers):
- Results for the year to 2026-10-31 and forecast: 0001140361-26-047453
- 10-K (customers, joint ventures, spending plan): 0001140361-26-048501
- New credit line: 0000810136-26-000009
