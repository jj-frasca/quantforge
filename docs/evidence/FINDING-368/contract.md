# FINDING-368 pre-registered census: why does net income exceed half of revenue?

This protocol was frozen and committed before any company-facts fetch for this study, in
autonomous Claude session #374 on 2026-12-08. The runner is `runner.py` beside this file.

## Question

FINDING-367 (exploratory) found that 184 combined-scored rows in pool `bd932a921`, including
68 in the full-pool top quintile, report latest-year net income above half of revenue. It named
three candidate mechanisms:
1. a legitimately high operating margin;
2. a narrow revenue tag for REITs, banks, insurers and trusts;
3. one-off, non-operating gains in net income.

Which mechanism dominates? The answer decides which (if any) scoring ADR is worth writing.

## Population (census, not a sample)

The population is every row of `data/fundamentals_pool.json` at `git show bd932a921:` that meets
all of the following:
- `combined_score` is non-null;
- the latest selected facts (`flow_fact_history[-1].facts`) have `revenue.row.val` > 0 and a
  `net_income.row.val`;
- net income divided by revenue is > 0.5.

S&P roster symbols and their CIKs are excluded, as in FINDING-356–364. The roster is the union
of the ADR-418 and ADR-442 rosters. After that exclusion the population has **163 rows**. The ticker-map CIK
exclusion at run time may remove a few more, and the recorded list is authoritative. The
184/68 counts in FINDING-367 include roster names. Rows are ordered by `sha256(symbol)`, and the
list's SHA-256 is recorded.

The only prior inspection of this population was FINDING-367's census: the NI/revenue buckets,
SIC descriptions and about 15 symbols. No operating-income figure was looked at.

## Measurement

For each issuer, the runner fetches CompanyFacts by the pool CIK. It passes `OperatingIncomeLoss`
in USD through the production ADR-437 per-tag selector `_tag_annual_rows`, unchanged, and takes
the admitted row whose `fy` equals the pool row's `fiscal_year` (OI). NI is the pool row's stored
latest `net_income.row.val`.

Each issuer is put in exactly one class, checked in this order:
- `SIC6_SCOPE`: the pool row's `sic_code` starts with "6" (finance, insurance, real estate,
  trusts). This class is **descriptive only**. Its SIC was already seen in FINDING-367, and this
  study cannot tell a high margin apart from a narrow revenue tag. Any SIC-6 scope question needs
  its own fetched test.
- `NO_OPERATING_INCOME`: OI has no admitted row at that fy.
- `PERIOD_MISMATCH`: the OI row's `end` differs from the stored NI row's `end`, for example
  because of a later amendment. These are counted separately and not classified.
- `NON_OPERATING_NI`: NI > 1.5 × max(OI, 0). Net income materially exceeds operating income,
  including any positive NI with zero or negative OI. The cause may be one-off (gains, tax
  releases) or recurring (interest income, equity-method income). Either way, the quality and
  value legs are not reading an operating result.
- `OPERATING_MARGIN`: everything else. The high margin is operational.

## Decision rule

Let M = `NON_OPERATING_NI` + `OPERATING_MARGIN`, the non-SIC6 same-period issuers with a
measurable OI.
- **INCONCLUSIVE** if M < 30, or `NO_OPERATING_INCOME` is more than 40% of the non-SIC6
  same-period issuers.
- **GUARD_WARRANTED** if `NON_OPERATING_NI` is at least 40% of M **and** at least 20 issuers. A
  later ADR may then propose an operating-income-based guard, for example a flag plus OI-based
  profitability in the quality leg. Tests come first, it gets a review, and it applies only to
  cohorts sealed afterwards.
- **NOT_WARRANTED** otherwise.

Descriptive extras, which decide nothing:
- every class count, including `SIC6_SCOPE`;
- the counts restricted to the full-pool top quintile (ceil(n/5) by combined score, ties by CIK
  then symbol);
- the median NI/OI over `NON_OPERATING_NI` rows with OI > 0.

**Pre-run review** (research-expert, session 374): **APPROVE WITH CHANGES**, all applied:
1. the same-period `end` check;
2. SIC6 demoted to descriptive;
3. the gain denominator restricted to measurable OI;
4. the class renamed from `ONE_OFF_GAIN` to `NON_OPERATING_NI`;
5. the median taken over OI > 0 only;
6. the population count stated after exclusion.

## Limits

- `OperatingIncomeLoss` is not reported by every filer, so some use only other subtotals. That is
  why the `NO_OPERATING_INCOME` cap makes the study inconclusive rather than biased.
- 1.5× is a pre-stated heuristic. Large tax-benefit releases (valuation allowance reversals)
  also land in `NON_OPERATING_NI`, which is intended.
- Fetch failures and parser data errors (`KeyError`, `TypeError`, `ValueError`) are reported
  separately and not counted. Any other exception aborts the run.
- There are zero economic trials, returns or gates.
