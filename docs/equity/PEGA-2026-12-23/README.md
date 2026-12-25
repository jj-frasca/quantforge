# Pegasystems (PEGA): 2026-12-23

**View: wait for the January retrial.** At $27.24 (close of 2026-12-21) the base case returns about 9.6 % a year
for three years, against an assumed 8 % for the index. That case already assumes the company pays $285M to its
rival Appian. A jury trial starting on 11 January could award far more. If the jury awards all the royalties Appian
is asking for, the return falls to about 1 % a year. A win adds less than two points.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Pegasystems sells workflow and customer-service software to large companies, increasingly as a cloud subscription.
The shares have halved since 2 January, when they were about $56.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 1,433 | 1,497 | 1,746 | 1,748 |
| Owner earnings, $M (operating cash − capital spending − stock pay) | 58 | 195 | 335 | 297 |
| Owner earnings, % of revenue | 4.0 | 13.1 | 19.2 | 17.0 |
| Operating income, % of revenue | 5.7 | 8.3 | 15.1 | 9.9 |

- **Growth slowed sharply.** The annual value of customer contracts grew 6 %, to $1,653M. In February management
  expected 15 %. The cloud part grew 20 %; maintenance fell 12 % and licences fell 6 %. Management blames its own
  execution and says cash flow may keep suffering for the rest of 2026.
- **Cash runs ahead of accounting profit.** Last year's $393M net income included the release of a tax allowance, so
  it is not a guide to earning power.
- **No debt.** The company holds $310M of cash and securities, and can borrow up to $200M from its bank.
- **Buybacks were expensive.** It bought 10.9M shares in nine months at an average of $39.73.
- **The founder has great influence.** Chief executive Alan Trefler owned about 45 % of the shares at the end of 2025.

## The Appian case

- In 2022 a jury found that Pegasystems took Appian's trade secrets, and awarded $2.04B. The award was overturned
  because the jury was told to put the burden of proof on the wrong side. Virginia's Supreme Court agreed in January 2026.
- The retrial is set for **11 January 2027**. In October the judge let Appian ask for royalties of $284.6M for sales
  activity and $1.36B for product changes. The jury may instead award the profits it finds were gained unfairly.
- Pegasystems denies the claim, says it cannot estimate the damages, and has not disclosed a reserve for this case.
- A separate case in Boston was settled in late November, on confidential terms, according to press reports.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −2 % | +4 % | +8 % |
| Final owner-earnings margin (15 % today, normalised) | 11 % | 16 % | 22 % |
| Exit multiple of owner earnings | 10 | 16.3 | 20 |
| Paid to Appian, $M | 1,645 | 285 | 50 |
| Value per share in 2029 | $7 | $36 | $66 |
| **Return a year from $27.24** | **−38.0 %** | **+9.6 %** | **+34.5 %** |
| Highest price today that earns 10 % a year | $5 | $27 | $50 |

**Two things could break the base case:** the verdict, and cash earnings falling towards accounting profit.

| | Paid to Appian, $M | Return a year | Price that earns 10 % |
|---|---|---|---|
| Base business, Pegasystems wins | 0 | +11.3 % | $28 |
| Base business, full royalties | 1,645 | +0.7 % | $21 |
| Base business, first verdict repeated | 2,060 | −2.4 % | $19 |
| Weak business, Pegasystems wins | 0 | −7.0 % | $16 |
| Weak business, smaller royalty | 285 | −9.5 % | $15 |

The weak business grows 2 % a year, ends with a 12 % margin and sells for 12 times owner earnings. These cases are
in `inputs-retrial.json`, written before either file was run.

- **Normalised margin.** Cash gives 17 % and accounting profit 10 %. Removing legal and restructuring costs raises
  both; a normal tax bill lowers both. I used 15 %.
- **Shares** are 168.6M, the diluted average for the third quarter.
- **Base multiple** is the company's own today, after cash.

## What would change the view

**It becomes attractive if** Pegasystems wins or settles for less than about $285M, contract value still grows at
least 6 %, and the price is below about $24. The weak business loses money even after a win, so a win alone is not enough.

**The base case is broken if** any of these happens:
- the jury awards more than about $500M;
- contract value grows less than 4 % on the year;
- free cash flow for 2026 comes in below $400M.

**Next review:** the verdict, or the fourth-quarter report expected in February 2027, whichever is first.

## Limits

- I assign no probability to the verdict. $285M in the base case is a placeholder, not an estimate.
- A large award would exceed the company's cash and bank line. It might have to borrow or issue shares, which the
  model leaves out. It also leaves out interest on an award, any tax relief on it, and the time an appeal would take.
- I did not find any December ruling in the case, but I did not check the court's own docket.
- Growth, margins and multiples are my judgement. The company was chosen because it scored well in the fundamentals
  pool outside the sealed cohorts and had fallen.
- The price is a Yahoo close. The model leaves out the $0.12 yearly dividend and buybacks.

## Sources

SEC EDGAR, CIK 1013857 (`facts.json` holds annual figures with accession numbers):
- 10-Q for the quarter to 2026-09-30: 0001013857-26-000058; results: 0001013857-26-000057
- Investor session, 2026-06-08: 0001013857-26-000039
- 10-K for 2025: 0001013857-26-000017; results and 2026 guidance: 0001013857-26-000015

Boston settlement: [World IP Review](https://www.worldipreview.com/trade-secrets/appian-and-pegasystems-settle-one-case-as-trade-secrets-retrial-looms)
