# Insperity (NSP): 2026-12-23

**View: fairly priced for a recovery that has only started; watch it.** At $41.83 (last trade of 2026-12-23) the base case returns about 10 % a year for three years, against an assumed 8 % for the index. It needs profit
per worker to nearly double. If health claims stop the recovery, the result is between −20 % and +4 % a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Insperity runs payroll, benefits and human resources for small and medium-sized companies. It becomes a joint employer of their staff, about 307,000 workers, and carries part of the cost of their health claims. That risk drives its profit.

| Year | 2023 | 2024 | 2025 | 12 months to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 6,486 | 6,581 | 6,812 | 6,900 |
| Operating profit, $M | 219 | 117 | −10 | 20 |
| Adjusted EBITDA, $M (before stock pay and one-time costs) | 354 | 270 | 131 | 157 |

- **Costs broke the profit twice.** In 2024 operating costs per worker rose 16 %. In 2025 gross profit per worker fell 15 %, as benefit costs rose faster than prices. Adjusted EBITDA fell by 63 % in the two years.
- **The recovery has started.** Last quarter gross profit per worker rose 8 % while benefit costs per person rose 4 %. The company forecasts adjusted EBITDA of $194M to $214M for 2026.
- **It costs some growth.** The number of workers fell 2 % last quarter, and the company expects a similar fall this quarter.
- **A new insurance contract limits large claims.** From 2026 its share of one person's yearly claims stops at $500,000, instead of $1M. The contract with UnitedHealthcare covers about 85 % of its health insurance and runs to the end of 2028.
- **The dividend is larger than today's owner earnings.** It costs about $92M a year. I estimate owner earnings of $79M before interest in 2026.
- **Most of the cash belongs to others.** It shows $599M in cash and securities, but only $119M is its own. The rest is taxes and wages held for clients. It owes $419M.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −3 % | +3 % | +5 % |
| Final owner-earnings margin (1.15 % today) | 0.6 % | 2.2 % | 2.9 % |
| Exit multiple of owner earnings | 9 | 13 | 14 |
| Value per share | $3 | $56 | $87 |
| **Return a year from $41.83** | **−56.5 %** | **+10.2 %** | **+27.5 %** |
| Highest price today that earns 10 % a year | $3 | $42 | $65 |

**The trend most likely to break the base case** is that health claims keep rising as fast as prices. Sales grow 1 % a year and the margin stays at 1.2 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Claims stop the recovery, exit multiple 11 | −20.4 % | $15.83 |
| Claims stop the recovery, exit multiple 13 | −15.3 % | $19.09 |
| Base business, exit multiple 11 | +4.4 % | $35.75 |

They are in `inputs-claims.json`, written before either file was run.

**Compared with history:** the margin is too thin for the comparison in [FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md), so there is no share of similar companies to report. The evidence for the base case is Insperity's own past. I estimate
that owner earnings were about 2.9 % of sales in 2023 and 1.9 % in 2024.

- **Starting margin** of 1.15 % is about $79M: the middle of the 2026 forecast less stock pay, capital spending, software set-up costs and a 28 % tax. The last 12 months alone would give less.
- **Base multiple** of 13 is well below today's 25, which rests on a weak year.
- **Shares** are 39.4M: 38.1M in October plus an allowance for unvested awards.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** gross profit per worker grows more than 6 % for two more quarters while the number of workers stops falling, or the price falls to about $35.

**The base case is broken if** any of these happens:
- benefit costs per person rise 7 % or more in a year;
- the 2027 forecast shows adjusted EBITDA below $230M;
- the number of workers falls more than 3 % in 2027;
- it cuts the dividend.

**Next review:** fourth-quarter results and the 2027 forecast in February 2027. January is when most clients renew, so that report shows whether they accepted the new prices.

## Limits

- A tenth of a point of margin changes the value by about $2.90 a share. No other input matters as much.
- Cash from operations swings by hundreds of millions with the day on which clients pay, so I built owner earnings from adjusted EBITDA.
- Growth, margins and multiples are my judgement. Yahoo had not yet published the daily close, so the price is its last trade of the day.

## Second check

I checked when the debt falls due on 2026-12-24. No input changed.

- **All $419M of its bank debt falls due on December 15, 2028, inside the forecast.** A $1M letter of credit also uses the credit line, and the inputs count it as debt. Cash and today's earnings up to that date would supply about $238M ([FINDING-419](../../findings/FINDING-419-debt-due-inside-the-forecast.md)). The credit line has $330M
  unused, but it ends on the same day. Insperity met its loan terms in September.

## Sources

SEC EDGAR, CIK 1000753 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30 and 2026 forecast: 0001000753-26-000101
- 10-Q (claims limit, debt): 0001000753-26-000104
- 10-K for 2025 (UnitedHealthcare contract, earlier adjusted EBITDA): 0001000753-26-000011
