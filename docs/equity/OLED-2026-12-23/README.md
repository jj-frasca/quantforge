# Universal Display (OLED): 2026-12-23

**View: not cheap enough before the Samsung licence is settled.** At $74.84 (close of 2026-12-21) the base case returns about 9.5 % a
year for three years, against an assumed 8 % for the index. That holds only if Samsung renews on similar terms and buyers still pay
21 times earnings. The licence runs out at the end of 2027, or 2029 if Samsung uses its option. At a multiple of 14 the same business
returns about −1 % a year, and with a worse contract about −18 %. The shares have lost 37 % in a year.
Cash was also lifted by a one-time tax refund: with normal taxes the base case returns about 2 %.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Universal Display makes the light-emitting materials in OLED screens and licenses the patents behind them. It has no debt.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 576 | 648 | 651 | 628 |
| Owner earnings, $M (operating cash − after-tax interest income − capital spending − patent purchases − stock pay) | −18 | 148 | 84 | 129 |
| Owner earnings, % of revenue | −3.2 | 22.9 | 13.0 | 20.6 |

- **Reported profit flatters 2026.** Third-quarter net income of $79M includes a $29M gain from marking up a private investment and
  a $7M currency gain. Operating profit for nine months fell 17 %, to $150M.
- **Third-quarter growth of 15 % is mostly not real growth.** A correction took $9.5M off last year's quarter. Without it, revenue
  grew about 8 %.
- **Materials earn less.** The gross margin on materials fell from 61 % to 54 % in nine months, and materials revenue fell 11 % on 2 %
  less volume.
- **Three customers bring in 85 % of revenue.** The largest brings in 46 %. The filing does not name them.
- **Patents are a running cost.** The company spent $117M on them in three and three-quarter years. Screens that count only
  equipment miss this. Its first basic patents expired between 2017 and 2020.
- **Cash is large:** $828M in cash and government bonds, about a quarter of the market value.
- **Buybacks came at higher prices.** It bought 2.1M shares in nine months for $193M, about $91 each.
- **Guidance fell.** The company expects 2026 revenue near $630M, the low end of its range.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −8 % | +4 % | +10 % |
| Final owner-earnings margin (20 % at the start) | 12 % | 22 % | 28 % |
| Exit multiple of owner earnings | 10 | 21.3 | 21.3 |
| Value per share in 2029 | $34.10 | $98.40 | $138.50 |
| **Return a year from $74.84** | **−23.1 %** | **+9.5 %** | **+22.8 %** |
| Highest price today that earns 10 % a year | $25.60 | $73.90 | $104.00 |

**The trend most likely to break the base case** is a worse Samsung contract. Revenue then falls 5 % a year and the margin drops to
14 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Worse contract, exit multiple 12 | −17.6 % | $31.50 |
| Worse contract, exit multiple 21.3 | −8.5 % | $43.10 |
| Base business, exit multiple 14 | −0.6 % | $55.20 |
| Base growth, margin stays at 20 % (added after the first run) | +6.8 % | $68.50 |
| Base growth, margin falls to 15 % (added after the first run) | −0.8 % | $54.90 |

The first three are in `inputs-samsung.json`, written before any file was run. The last two are in `inputs-cash.json`.

- **Starting margin** is the last twelve months' cash, rounded down. It is well above last full year's 13 %, when stock and unbilled
  sales tied up cash. The added cases show what happens if that repeats.
- **Cash** is $785M: the September balance less my estimate of October's buybacks and the dividend due on 31 December.
- **Claims** of $57M are the retirement plan.
- **Left out:** a $57.5M tax refund claimed from Korea, which a 2025 court ruling made less certain, and about $75M of private
  investments. Together they are worth at most $2.60 a share after the related US tax.
- **Base multiple** is the company's own today, after cash. It is high for a business that is not growing.
  It also departs from the index's rule for contracts that end near the end of the forecast. I kept it because this contract has
  been replaced once before, in 2022. Following the rule means reading the multiple-of-14 row above as the main case.
- **Shares** are 45.6M: October's count plus my allowance for unvested stock.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** Samsung extends or renews on terms that keep royalties near today's level,
and the materials margin is back above 58 %. A price near $55 would also do it, since the base business then earns 10 % even if the
multiple falls to 14.

**The base case is broken if** any of these happens:
- the Samsung licence ends or is renewed at clearly lower rates;
- the materials margin falls below 50 %;
- 2027 revenue guidance is below $630M;
- patent purchases stay at $50M a year.

**Next review:** late February 2027, with full-year results and 2027 guidance.

## Limits

- The filing does not say what terms would apply if Samsung uses its two-year option.
- Samsung is probably the largest customer, but the filing does not say so.
- Revenue includes estimates of future volumes, which the company revises each quarter.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Second check

I checked taxes against the September report on 2026-12-24. No input changed.

- **I counted a one-time tax refund as normal cash.** The US Treasury paid the company $39M in January 2026. It paid $21M of income tax
  in the last 12 months, after refunds, against a charge of $52M.
- **With tax at the full charge,** the margins would be 4.9 points lower and the base case would return 2.2 % a year, not 9.5 %. A worse Samsung
  contract would give about −24 % to −7 % ([FINDING-417](../../findings/FINDING-417-low-cash-taxes.md)).

## Sources

SEC EDGAR, CIK 1005284 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001193125-26-436136; 10-Q: 0001193125-26-436148
- 10-K for 2025: 0001193125-26-059371
