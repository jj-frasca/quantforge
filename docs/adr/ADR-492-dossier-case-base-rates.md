# ADR-492: How often do companies do as well as a dossier's cases assume?

- **Status:** Accepted, 2026-12-24 (autonomous session #445). Written and committed before any of the data was downloaded.
- **Scope:** company dossiers (ADR-489). No price, return, portfolio or sealed cohort is involved.

## Problem

There are 76 dossiers. Each has a bear, base and bull case and most have a stress case, all "with no
probabilities". Most base cases return more than the assumed 8 % for the index. That could mean the
companies are cheap, or that I am too hopeful in the same way 76 times. Nothing in the repository can
tell the two apart.

## Decision

Compare what each case assumes about the business with what US-listed companies actually did over
three years. The comparison covers the operating part of a case only: growth and margin. It does not
cover the exit multiple.

**Source.** SEC XBRL "frames": one request returns one figure for one calendar year for every filer,
including companies that later failed or were bought. Years 2009 to 2025. The User-Agent is generic.

**Owner earnings** of a company-year = operating cash − capital spending − stock pay + 0.75 × interest
paid. This is ADR-489's definition, before interest, with a flat 25 % tax effect.

| Item | Tags |
|---|---|
| Revenue | the largest of `Revenues`, `RevenueFromContractWithCustomerExcludingAssessedTax`, `RevenueFromContractWithCustomerIncludingAssessedTax`, `SalesRevenueNet` |
| Operating cash | `NetCashProvidedByUsedInOperatingActivities` |
| Capital spending | the larger of `PaymentsToAcquirePropertyPlantAndEquipment`, `PaymentsToAcquireProductiveAssets` |
| Stock pay | the larger of `ShareBasedCompensation`, `AllocatedShareBasedCompensationExpense` |
| Interest paid | `InterestPaidNet`, else `InterestPaid`, else zero |

A company-year missing any item except interest is dropped.

**Window.** For a start year *y* (2010 to 2022):
- start margin = mean owner-earnings margin of *y*−1 and *y*;
- end margin = mean of *y*+2 and *y*+3;
- **growth ratio** = (revenue in *y*+3 × end margin) ÷ (revenue in *y* × start margin).

Two-year means are used because dossiers start from a normalised margin, not from one year.

**Eligible starts:** revenue of $100M to $20B in *y*, and a start margin of 2 % to 40 %. Dropped: filers
that report `InterestAndDividendIncomeOperating`, `PremiumsEarnedNet` or
`RealEstateInvestmentPropertyNet` in *y* (banks, insurers and property companies).

**Matching.** A case is compared with windows in the same start-margin band: 2–6 %, 6–12 %, 12–20 % or
20–40 %. A case's own ratio is (1 + growth)^years × final margin ÷ current margin. Cases that do not run
three years, or whose current margin is outside 2–40 %, are listed and left out.

**Stress case:** the lowest ratio in a dossier's other `inputs-*.json` files, if it is below the base ratio.

## What is reported, and how it will be read

1. For each base case, the share of matching windows that did at least as well. The headline is the
   median over dossiers.
   - below 40 %: my base cases are hopeful about the business;
   - 40 % to 60 %: no sign of a lean either way;
   - above 60 %: they are cautious.
2. For each stress case, the share of windows that did as badly or worse. If the median is above 25 %,
   a stress outcome is common, and the index should say so.
3. The same shares for bear and bull cases.

Companies that stop filing inside the window have no end figure. Both bounds are shown: all of them
counted as worse than the case, and all counted as better. Shares are also shown by start year, because
overlapping windows share the same economy. A bootstrap that resamples companies gives the interval for
each share.

**The thresholds, bands, tags and eligibility rules do not change after the data is seen.** Extra looks may be
added and must be labelled as unplanned.

## Alternatives considered

- **Use the 76 companies' own history.** Rejected: they were picked because their recent scores are
  good and they still exist, so their past looks better than a typical company's.
- **Use price returns.** Rejected: it would touch the blindness rules of ADR-454 and ADR-480, and
  would answer a different question.
- **Change published cases to match the result.** Not decided here. A lean, if found, is reported beside
  the cases.

## Limits known in advance

- Frames keep the latest filed value, so restatements are included.
- A company can grow by buying others. The ratio does not remove that.
- The companies in the dossiers were chosen for good scores, so the matching windows are a rough comparison, not a
  forecast for any one company.
- Doing well as a business is not the same as a good return on the share price.

## Reversal

Delete the module, the script and the finding. No dossier depends on them.

## Added after the planned results were seen, 2026-12-24

**Unplanned look.** For each dossier, the growth ratio that would earn 8 % a year (the index) and 0 % (money
back) at today's price, holding the base case's exit multiple and claims, and the share of matching
windows that reached it. It answers the question a reader asks next. It has no threshold and decides
nothing. No planned rule, band or tag was changed.

**Source files.** `docs/evidence/ADR-492/windows.json.gz` holds every window as filer number, start year, start
margin and ratio. `report.json` is rebuilt from it by `scripts/dossier_base_rates.py report`. Later
dossiers or edits change the report, so it describes the dossiers of 2026-12-23.

Results: [FINDING-414](../findings/FINDING-414-dossier-case-base-rates.md).
