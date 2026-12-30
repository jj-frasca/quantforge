# FINDING-578: the return table missed or miscounted dividends for 94 share classes

- **Date** 2026-12-29
- **Session** Claude #462
- **Tables** [ADR-477](../adr/ADR-477-dividends-from-xbrl-per-share-facts.md) (dividends) and [ADR-479](../evidence/ADR-479/README.md) (monthly returns), both rebuilt
- **Seen** dividends, share counts and prices only. No fundamental was read, no companies were ranked, and no portfolio was formed.

**Answer: repaired.** These tables feed the profitability study proposed in ADR-480, which has not been frozen or run. An earlier check, FINDING-572, covered prices and final payouts but not dividends.

| | Before | After |
|---|---|---|
| Years in which a surviving company paid and the table had nothing | 51 | **0** |
| Years in which it paid nothing and the table had a dividend | 37 | **19** |
| Paying years within 5 % of yfinance | 80.6 % | **85.5 %** |
| Average difference from yfinance, share of the price | 0.165 % | **0.121 %** |

These are 5,609 July-to-June years of surviving companies. Much of what remains is timing, or yfinance counting spin-offs as dividends.

**What was wrong**

- **Missing dividends.** Companies with two share classes tag each class separately, so Hershey, Tyson, Constellation Brands, Baker Hughes and Erie showed none. Plum Creek and Transocean used unusual tags. Xerox's stopped when a new holding company began to file.
- **Money that common shareholders never got.** Where only total cash was tagged, it could include preferred dividends (Citigroup, Bank of America, Allergan, SVB) or payments to partners and minority owners (BXP, Wynn, both Fox companies, News Corp).
- **One quarter read as a year.** Visa tags its quarterly rate as the total for the year, so the table held a quarter of its dividend. A new rule catches this where the quarters are tagged too.
- **Lost special dividends.** Examples are SAIC's $4.00, Vornado's $1.95 and Newmont's $0.88.

**How much it matters**

| | |
|---|---|
| Company-years whose return changed | 314 |
| Average size of those changes | 1.0 % of the price |
| Largest | +9.4 % (Transocean, 2014–15) |
| Average over all companies, by year | +0.01 % to +0.06 % |
| Average change, companies that later left the index | +1.2 % (48 company-years) |
| Average change, surviving companies | +0.4 % (266 company-years) |

The average company barely moves. A study that holds a few dozen companies could notice the change.

**What could still be wrong**

- **Two banks still show no dividend.** First Republic and Signature reported to the bank regulator, not the SEC. National Semiconductor lacks one quarter.
- **Departed companies were checked less well.** There is no yfinance history for them. I compared their tags with their cash payments, and looked for gaps and implausibly small amounts. An error that repeats in both tags would pass.
- **General Growth's payout of August 2018 is not included.** Shareholders chose between cash and new shares, and the terms need their own treatment.
- **Some quarters are a year's total divided by four,** or two rates that add up to the year. The year is right, and a single quarter can be slightly off.

I took 986 quarters for 80 share classes from 181 passages in SEC reports. A script checked that each amount, or the yearly total it belongs to, appears in the report it cites.

## National Semiconductor's missing quarter

**No omitted common dividend was identified from June 2011 through
closing.** Carrying the previous $0.10 payment forward would add cash
without support from the filings.

- The [March 8-K](https://www.sec.gov/Archives/edgar/data/70530/000007053011000007/form8k_031011.htm)
  gives March 21 as the record date and April 11 as the payment date.
  Both precede the first June mark for `0000070530:NSM`.
- In its [June 9 release](https://www.sec.gov/Archives/edgar/data/70530/000007053011000019/form8k_060911.htm),
  National said it would neither declare nor pay further dividends while
  the merger was pending. [Merger agreement §6.02(f)](https://www.sec.gov/Archives/edgar/data/70530/000104746911005185/a2204001zdefm14a.htm)
  restricts distributions subject to exceptions including Texas Instruments'
  written consent. The announcement alone cannot rule out a later waiver.
- The [September 23 closing filing](https://www.sec.gov/Archives/edgar/data/70530/000009747611000043/d8k09232011national.htm)
  confirms the $25 cash consideration. [ADR-478](../evidence/ADR-478/values.json)
  already records it after the 2011-08 mark. It belongs only in the ending step.

The quarter remains absent from ADR-477. This source check leaves coverage
counts unchanged and does not convert other missing quarters to zero.

## General Growth common stock ended in August 2018

**Adding a special dividend to the existing price series would double
count part of the acquisition.** [The aliases](../evidence/ADR-474/aliases.json)
carry `0001496048:GGP` into Brookfield Property REIT (BPR) through June
2019. There is no [ending entry](../evidence/ADR-478/values.json).
That amounts to carrying one BPR share for each old share. The issuer
survived, but its public common stock did not.

[The closing filing](https://www.sec.gov/Archives/edgar/data/1496048/000119312518263673/d618193dsc13e3a.htm)
reports the following consideration per ordinary public share, before
fractional settlement. The last column includes the August 28 cancellation
payment exactly once.

| Election | August 27 distribution | Total cash including $0.312 |
|---|---|---:|
| None | $14.33 and 0.376 Brookfield Property Partners (BPY) units | $14.642 |
| Cash | $14.33 and 0.376 BPY units or BPR Class A shares | $14.642 |
| Stock | 0.986 BPY units or BPR Class A shares | $0.312 |

[Due bills](https://www.sec.gov/Archives/edgar/data/1496048/000119312518229773/d590754d425.htm)
carried the distribution with the stock after the July 27 record date.
The [election announcement](https://www.sec.gov/Archives/edgar/data/1545772/000114420418046076/tv501607_ex99-1.htm)
already included the cancellation cash in its totals. None of the three
paths gives one BPR share plus the distribution. The September-quarter
$0.315 in [the dividend review](../evidence/ADR-477/reviewed.json) is a
successor dividend [declared August 28 for August 31 holders](https://www.sec.gov/Archives/edgar/data/1496048/000149604818000042/ggp9301810q.htm).
Spreading it over July–September puts one third before the new class existed.

**Before using this class**, separate the old and new marks and review the
mixed consideration under ADR-478 §2. For a non-elector, the required
share leg is BPY. Obtain an admitted BPY mark under §4, then handle the
ending once under ADR-479 §3. Do not substitute the BPR mark for BPY.

For this check I retrieved the 16 August–October 2018 reports listed in
[the ADR-474 manifest](../evidence/ADR-474/filings.json.gz) using its
fetcher's trust and accession mapping. None matched the archived SHA-256
digest. For example, [Dreyfus](https://www.sec.gov/Archives/edgar/data/857114/000085711419000001/lp1078.htm)
returned the same bytes twice with digest starting `82e1871025a3`, against
`9a1d99170812` in the manifest. This establishes a reproduction problem,
without showing that holdings changed. Use the original verified corpus
to check BPY coverage. No replacement marks or returns were computed.

**Scope.** The [2017 annual filing](https://www.sec.gov/Archives/edgar/data/1496048/000149604818000009/0001496048-18-000009-index.htm)
lists SIC 6798. That falls within ADR-480's financial exclusion. This
class defect alone gives no reason to infer an effect on the proposed
profitability test. No scores, portfolio or test outcomes were inspected.
