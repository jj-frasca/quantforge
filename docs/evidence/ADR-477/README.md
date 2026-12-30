# ADR-477 evidence: quarterly dividends per share, 2011-06 to 2026-06

- **Date:** 2026-12-17 (session #415)
- **Scope:** dividends, average share counts and prices only. No earnings, sales, assets or other
  fundamental was saved, read or computed, and no portfolio was formed.

**Revised 2026-12-29** (session #462, ADR-477 rules 10 and 11). [FINDING-578](../../findings/FINDING-578-dividend-repair.md)
says what was wrong and how much changed. The figures below are the revised ones.

## Result

Every ADR-467 class, from the tags its registrants filed in XBRL (`fetch_facts.py`, 806 registrants) and
from `reviewed.json`.

| June-to-June memberships, 2011 to 2025 snapshots | Count |
|---|---|
| Four quarters found | 6,245 |
| Three | 44 |
| Two | 98 |
| One | 37 |
| None (most of them pay no dividend) | 1,118 |
| A quarter left as `review` | 2 |
| **Total** | **7,544** |

| Support for each paying quarter, where both kinds of source exist | Quarters |
|---|---|
| Per-share tag and cash per share agree | 19,102 |
| Per-share tag only | 2,400 |
| Cash per share only | 1,495 |
| A company filing (`reviewed.json`) | 561 |
| Only the year's total | 21 |

The two `review` quarters are Goldman Sachs 2011-12 (the cash total includes preferred dividends; no
filing for the quarter's rate was found) and FMC Technologies 2016-12 (TechnipFMC's later filing tags
Technip's €2.00, and FMC Technologies paid none). Neither is used.

## Check against yfinance, surviving members only

Dividends paid from July to June, as a share of the average month-end price, for each class in the 2026
snapshot plus Xerox and Zions. The first version of this page used the June price and a slightly
different set, so its figures are not comparable.

| Measure | Before the revision | Revised |
|---|---|---|
| Class-years compared (4,767 paid in yfinance) | 5,609 | 5,609 |
| Mean difference | +1.5 basis points of price | +3.4 |
| Mean absolute difference | 16.5 basis points | 12.1 |
| Paying class-years within 5 % of yfinance's dividend | 80.6 % | 85.5 % |
| Paying class-years with nothing found here | 51 | 0 |
| Non-paying class-years with a dividend here | 37 | 19 |

Quarters that fall either side of the June boundary explain much of the absolute difference: the month
of payment is unknown (ADR-477 rule 6). The largest differences that remain were read:

- **yfinance counts separations as dividends.** Mondelez 2012, Danaher 2016, Expedia 2011 and Johnson
  Controls 2016. Here they are ADR-476 separations. It also rescales earlier dividends after some of them.
- **yfinance misses specials.** Brown-Forman's $4.00 (2012) and Iron Mountain's 2014 distribution, which
  was paid mostly in stock.
- **yfinance's COR series** for 2018 to 2020 does not match AmerisourceBergen's dividends.
- **Annual variable dividends** (CME, Progressive, PACCAR) are declared in December and paid in January,
  so a year's figure can land in the next class-year.

The rules and corrections were written while reading these results, so the figures above are not an
independent test of them.

## Reviewed quarters

`reviewed.json` holds two lists. `periods` has 986 quarters of 80 classes from 181 passages in annual and
quarterly reports, each replacing whatever the tags say. `dividends` holds 37 quarters: specials the tags
miss or put in the wrong quarter (Costco 2023, LyondellBasell 2022, S&P Global 2012, Dr Pepper 2018), specials that the
5 % bound holds back until a filing confirms them (TransDigm, Nordstrom, Limited Brands and others), and
quarters that the tags fill wrongly (VeriSign 2011-12, Arch Capital 2024-25, Frontier 2017). Every entry
links to its filing on sec.gov.

## Known fault, not repaired yet

**A dividend can be on the wrong share basis when a report was filed around a split.** `build_dividends.py` dates each split on the first day of
the month in which its price step closes, not on the day it took effect. A report filed earlier in that month than the real split is then left on the old basis: with a
4-for-1 split, four times too high. If a step spans several months, a report can also be divided when it should not be. An outside reviewer found this on 2026-12-30, and an
invented example confirmed it. How many of the 108 split steps are touched has not been counted. The returns of ADR-479 use these dividends. Do not use either table until the splits
carry their real dates and both tables are rebuilt.

## Files

| File | Content |
|---|---|
| `fetch_facts.py` | Downloads the dividend and share-count tags from EDGAR's company facts |
| `build_dividends.py` | Writes the two files below from them, ADR-474's marks and ADR-475's splits |
| `dividends.csv.gz` | Per class and fiscal quarter: dividend per share on the final share basis, source, status |
| `summary.json` | The counts above |
| `reviewed.json` | Quarters set from company filings |
