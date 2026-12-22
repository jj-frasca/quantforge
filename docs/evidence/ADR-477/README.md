# ADR-477 evidence: quarterly dividends per share, 2011-06 to 2026-06

- **Date:** 2026-12-17 (session #415)
- **Scope:** dividends, average share counts and prices only. No earnings, sales, assets or other
  fundamental was saved, read or computed, and no portfolio was formed.

## Result

Every ADR-467 class, from the tags its registrants filed in XBRL (`fetch_facts.py`, 806 registrants).

| June-to-June memberships, 2011 to 2025 snapshots | Count |
|---|---|
| Four quarters found | 6,149 |
| Three | 80 |
| Two | 101 |
| One | 38 |
| None (most of them pay no dividend) | 1,174 |
| A quarter left as `review` | 2 |
| **Total** | **7,544** |

| Support for each paying quarter, where both kinds of source exist | Quarters |
|---|---|
| Per-share tag and cash per share agree | 19,128 |
| Per-share tag only | 2,488 |
| Cash per share only | 1,891 |
| A company filing (`reviewed.json`) | 22 |
| Only the year's total | 26 |

The two `review` quarters are Goldman Sachs 2011-12 (the cash total includes preferred dividends; no
filing for the quarter's rate was found) and FMC Technologies 2016-12 (TechnipFMC's later filing tags
Technip's €2.00, and FMC Technologies paid none). Neither is used.

## Check against yfinance, surviving members only

Dividends paid from July to June, as a share of the June price, for each class in the 2026 snapshot.

| Measure | Value |
|---|---|
| Class-years compared | 5,575, of which 4,743 paid in yfinance |
| Median difference | 0 |
| Mean difference | −4.2 basis points of price |
| Mean absolute difference | 11.5 basis points |
| Paying class-years within 5 % of yfinance's dividend | 85.8 % |
| Paying class-years with nothing found here | 47 |
| Non-paying class-years with a dividend here | 32 of 832 |

Quarters that fall either side of the June boundary explain much of the absolute difference: the month
of payment is unknown (ADR-477 rule 6). The largest differences that remain were read:

- **yfinance counts separations as dividends.** Mondelez 2012, Danaher 2016, Expedia 2011 and Johnson
  Controls 2016. Here they are ADR-476 separations.
- **yfinance misses specials.** Brown-Forman's $4.00 (2012) and Iron Mountain's 2014 distribution, which
  was paid mostly in stock.
- **yfinance's COR series** for 2018 to 2020 does not match AmerisourceBergen's dividends.
- **Not covered here.** ConocoPhillips' variable returns of cash (2022) are not tagged as dividends.
  Hershey, Tyson and Baker Hughes tag per share class only, so nothing is found for them.
- **Annual variable dividends** (CME, Progressive, PACCAR) are declared in December and paid in January,
  so a year's figure can land in the next class-year.

The rules in ADR-477 were written while reading these results, so the figures above are not an
independent test of them.

## Reviewed quarters

`reviewed.json` holds 37 quarters, each with a link to a filing on sec.gov: specials the tags miss or put in
the wrong quarter (Costco 2023, LyondellBasell 2022, S&P Global 2012, Dr Pepper 2018), specials that the
5 % bound holds back until a filing confirms them (TransDigm, Nordstrom, Limited Brands and others), and
quarters that the tags fill wrongly (VeriSign 2011-12, Arch Capital 2024-25, Frontier 2017).

## Files

| File | Content |
|---|---|
| `fetch_facts.py` | Downloads the dividend and share-count tags from EDGAR's company facts |
| `build_dividends.py` | Writes the two files below from them, ADR-474's marks and ADR-475's splits |
| `dividends.csv.gz` | Per class and fiscal quarter: dividend per share on the final share basis, source, status |
| `summary.json` | The counts above |
| `reviewed.json` | Quarters set from company filings |
