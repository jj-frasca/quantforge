# The Boston Beer Company (SAM): 2026-12-23

**View: a sound, debt-free business at a price that already assumes stability. Not cheap enough.** At
$212.26 (close of 2026-12-21) the base case returns about 7.2 % a year for three years, slightly less
than an assumed 8 % for the index. The base case earns 10 % a year only from about **$196** or lower.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

| | 2022 | 2023 | 2024 | 2025 | Trailing year to 2026-09-26 |
|---|---|---|---|---|---|
| Revenue, $M | 2,090 | 2,009 | 2,013 | 1,965 | 1,908 |
| Net income, $M | 67 | 76 | 60 | 110 | −72 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 95 | 184 | 154 | 194 | 163 |
| Owner earnings, % of revenue | 4.6 | 9.2 | 7.6 | 9.9 | 8.5 |

- **Volume is the problem.** Shipments fell 4.7 % in 2025, and 5.4 % in the first nine months of 2026.
  Twisted Tea, Truly and Samuel Adams are declining. Sun Cruiser and Angry Orchard are growing, but
  not enough. Revenue fell less, 3.6 %, because of pricing and mix.
- **Margins are improving anyway.** Gross margin was 50.5 % in the first nine months of 2026, against
  49.7 % a year earlier. The company expects 49 % to 50 % for the year.
- **Reported cash flatters the business a little.** Capital spending has run $18M to $37M a year below
  depreciation since 2023. A shrinking brewer can do that for a while, not for ever.
- **Shares are falling.** Diluted shares went from 12.3M in 2023 to 10.2M in the latest quarter. The
  company bought back $202M in 2025, against $194M of owner earnings.
- **One holder decides.** The founder owns all the Class B shares, which elect most of the board and
  approve any sale of the company.
- **Management is new.** A new chief executive started on 2026-11-23, and the finance chief is interim.

## What a simple screen misses

A screen shows $308M of cash and no debt. It also holds an **unpaid court judgment of $194.5M**, about
$19 a share before tax. On 2026-04-06 a jury found for Ardagh, a can supplier, over minimum purchase
volumes. The company is contesting it and has accrued it in full. After it, net cash is about $114M
before any tax relief. The same charge makes trailing net income negative, so a price-to-earnings
screen fails too. Excluding it, the company guides to $9.00 to $10.50 a share for 2026, so the price
is about 22 times the midpoint.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −5 % | −1 % | +3 % |
| Final owner-earnings margin (7.5 % today, normalised) | 4 % | 7.5 % | 9.5 % |
| Exit multiple of owner earnings | 10 | 15 | 18 |
| Judgment paid, $M | 194.5 | 146 (25 % tax relief) | 0 |
| Value per share in 2029 | $102 | $261 | $432 |
| **Return a year from $212.26** | **−21.8 %** | **+7.2 %** | **+26.8 %** |
| Highest price today that earns 10 % a year | $76 | $196 | $325 |

The normalised 7.5 % sits between the roughly 5.5 % net margin before litigation and 2025's 9.9 % cash
margin. The growth rates, exit multiples and tax relief are my judgement; no filing supports them
directly. The spread is wide because three things move together in each case: volume, margin and the
multiple. The price needs a 16.6 times exit in the base case to earn 10 %.

## What would change the view

**Look again if** the price falls below about $196 with the facts unchanged, or if shipments stop
falling for two quarters in a row with gross margin at 50 % or more.

**The base case is broken if** any of these happens:
- shipments fall more than 6 % in fiscal 2027;
- gross margin falls below 48 % for a full year;
- owner earnings fall below 6 % of revenue over a trailing year;
- the judgment grows, or is paid with new long-term debt.

**Next review:** fourth-quarter results and 2027 guidance, due in February 2027.

## Limits

- The company was chosen by judgement from the 45 highest unflagged combined scores in the fundamentals
  pool that lie outside the sealed cohorts. That is not a random pick and says nothing about the score.
- Competitors' plans and alcohol demand trends were not studied in depth.
- The module models no buybacks. Repurchases below fair value would add to the return, and repurchases
  above it would take away.
- The price is a Yahoo close, not adjusted for anything. SAM pays no dividend.

## Sources

All from SEC EDGAR, CIK 949870. `facts.json` holds each annual figure with its accession number.
- 10-Q for the quarter to 2026-09-26: 0001193125-26-428979 (cash, accrued judgment, shares, volumes)
- Earnings release, 2026-10-22: 0001193125-26-428973 (guidance, depletions, margins)
- 10-K for 2025: 0001193125-26-067467 (annual volumes)
- 8-K on the verdict, 2026-04-10: 0001193125-26-151266
- 8-K on the chief executive, 2026-11-19: 0001193125-26-468550; on the finance chief, 2026-08-20:
  0001193125-26-359163

Recompute with `scripts/company_dossier.py evaluate <this folder>/inputs.json`. A test checks that `result.json` still follows
from `inputs.json`.
