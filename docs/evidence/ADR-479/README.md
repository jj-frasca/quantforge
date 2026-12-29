# ADR-479 evidence: monthly total returns per class

- **Date:** 2026-12-18 (session #417)
- **Scope:** combines ADR-474 marks, ADR-475 splits, ADR-476 separations, ADR-477 dividends and ADR-478
  ending values. No return statistic is reported here, no fundamental was read, and no portfolio was
  formed: no study using these returns is registered yet.

## Result

| | Count |
|---|---|
| Classes with marks | 805 |
| &nbsp;&nbsp;marked at 2026-06 | 518 |
| &nbsp;&nbsp;last mark at an earlier June (left the index then) | 147 |
| &nbsp;&nbsp;end with an ADR-478 value | 131 |
| &nbsp;&nbsp;end in ADR-478's pending list (no ending step) | 9 |
| Steps | 89,200 |
| &nbsp;&nbsp;between two marks, the same steps ADR-475 examined | 89,069 |
| &nbsp;&nbsp;ending steps | 131 |
| Return computed | 89,196 |
| Not computed: an ending leg without a price | 4 |

| Flag (a step can carry several) | Steps |
|---|---|
| `gap`: the step spans more than one month | 497 |
| `large move`: ADR-475 found no ratio, and no split or separation explains it | 330 |
| `split unconfirmed`: a 3-for-2, 4-for-3 or 5-for-4 change without a filing, so not used | 11 |
| `dividend under review`: a month of a quarter ADR-477 left as `review` | 6 |
| `ending lower bound`: a contingent right was valued at zero | 5 |
| `ending unpriced` | 4 |
| `ending after effective month`: the value comes from a later month | 4 |

`summary.json` holds the same counts. No flag is resolved in this table. A study must say what it does
with each one before it looks at any outcome.

## Check against yfinance, surviving classes only

`check_yfinance.py` compares each one-month step with the change in yfinance's adjusted close, for
classes in the 2026 snapshot. yfinance is a check, not an input, and only the differences are reported.
Each month is valued at its last XNYS session from the pinned ADR-457 calendar. If the vendor has no
close on that exact session, the step is counted as unavailable; an earlier close is never used.

| Measure | Value |
|---|---|
| Candidate steps (one-month, non-ending, class in the 2026 snapshot) | 67,391 |
| Unavailable: no vendor close on a month's last session | 993 |
| Steps compared | 66,398 (471 tickers) |
| Median absolute difference | 18.7 basis points |
| Mean difference | −0.01 basis points |
| Within 0.1 % / 0.5 % / 1 % / 5 % | 30.9 % / 90.0 % / 99.0 % / 99.96 % |
| Months without a dividend here, within 0.1 % | 96.5 % of 11,947 |

Most of the difference is dividend timing. yfinance applies a dividend on its ex-date. Here it is spread
over the quarter (ADR-477 rule 6). 28 steps differ by more than 5 %, of two kinds:
- **Special dividends** (Symantec 2016 and 2020, KLA 2014, TransDigm, Iron Mountain). Over the quarter
  the two agree: KLA's October to December 2014 is 1.1179 here and 1.1172 in yfinance.
- **Spin-offs**, which yfinance adjusts in its own way or not at all (Danaher and Fortive in 2016,
  +65 % in yfinance; Expedia, Ventas, Lennar, AT&T, DuPont, Aptiv). Here the separated company's
  shares are priced from fund filings (ADR-476).

The rules were not changed after this comparison. Dot's review (QF-ADR474-PRICE-QA-01) asked for
dated sessions and the full denominator. With both in place the compared set and every figure above are
unchanged, so the first version had used no stale close. This is still a consistency check on survivors.
It does not validate mergers, delistings or data rights.

**Changed on 2026-12-29:** ADR-474's fourth revision moved one January 2016 price from old Chubb to ACE.
Three steps replaced three others.

**Changed again on 2026-12-29:** ADR-477's dividends were repaired for 94 classes
([FINDING-578](../../findings/FINDING-578-dividend-repair.md)). The steps and flags above are the same. Returns
changed in 314 class-years. The comparison above was run again and shows the new figures; before, the mean
difference was −0.17 basis points, and 94.5 % of the months without a dividend agreed within 0.1 %.

## Spot checks

These steps were compared with the events behind them:
- Apple, August 2020: the 4-for-1 split and the dividend give +21.5 %.
- Abbott, January 2013: the AbbVie shares ($36.69 per old share) are in the step.
- Goodrich, July 2012: the $127.50 cash ending.
- Coventry, May 2013: $27.30 plus 0.3885 Aetna.

Sara Lee, June 2012, shows the cost of ADR-477's even spread. The $3.00 special (on the old basis) was
paid in June, but a third of it is counted in each of April, May and June. The quarter's total is
right. Its monthly path is not. The same holds for every special dividend.

## Files

| File | Content |
|---|---|
| `build_returns.py` | Builds the files below from the committed ADR-474 to ADR-478 tables, in about 2 seconds |
| `returns-2011-2018.csv.gz`, `returns-2019-2026.csv.gz` | One row per step, split by the `by` month: months, gross return, split, separation value, dividends on the `after` basis, whether it is an ending, flags. A blank split, separation or dividend means 1, 0 or 0 |
| `summary.json` | The counts above |
| `check_yfinance.py` | The comparison above. It needs network access the first time, to download the prices |
