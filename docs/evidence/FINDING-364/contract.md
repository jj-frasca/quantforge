# FINDING-364 pre-registered census: why are stale pool rows stale?

This protocol was frozen and committed before any company-facts fetch for this study, in
autonomous Claude session #373 on 2026-12-07. The runner is `runner.py` beside this file.

## Question

After ADR-437 and ADR-438, 424 rows in pool `0b584aa22` still carry ADR-436's
`stale_latest_fiscal_year` flag: their latest selected fiscal year is 2023 or earlier.
FINDING-361 found that switching between the three listed revenue tags explains only a
minority of stale rows, and ADR-438 has since recovered that minority. Is the rest
- **inactive filers**, which file no newer 10-K at all, so the guard is the right answer; or
- **active filers that report revenue under a tag `_REVENUE_TAGS` does not list**, such as
  `RevenuesNetOfInterestExpense` or `RevenueFromContractWithCustomerIncludingAssessedTax`,
  so adding tags would recover them?

## Population (census, not a sample)

The population is every row of `data/fundamentals_pool.json` at `git show 0b584aa22:` that
carries `stale_latest_fiscal_year`. ADR-418 roster symbols and their CIKs are excluded, as
in FINDING-356–363, so this study takes no look at the sealed cohort. The rows are ordered
by `sha256(symbol)`, and the list's SHA-256 is recorded. The only prior inspection of this
population was a count of rows and their currently selected revenue tag names. No
alternative tag was looked at.

## Measurement

For each issuer, the runner fetches CompanyFacts by the pool CIK. Every us-gaap tag and unit
is passed through the production ADR-437 per-tag selector, `_tag_annual_rows`, unchanged.
Each issuer is then classified, comparing against the row's stored `fiscal_year` (current):
- `NOT_FILING_NEWER`: no tag in any unit has an admitted FY 10-K row with fy greater than
  current. The issuer has filed no newer annual report under us-gaap.
- `OTHER_REVENUE_TAG`: some **revenue-like** USD tag that is not in `_REVENUE_TAGS` has an
  admitted row with fy greater than current. A tag is revenue-like if its name contains
  "Revenue" or "Sales" and none of: Cost, Deferred, Unbilled, Receivable, Remaining, Unearned,
  Liabilit, Asset, Proceeds, Payment, Percent, Gain, Loss, Allowance, Reserve.
- `FILING_NO_REVENUE_TAG`: newer annual rows exist, but under no revenue-like tag.

## Decision rule

- **INCONCLUSIVE** if fewer than 50 issuers are evaluated.
- **ADR_WARRANTED** if all of the following hold. An ADR will then propose adding those tags to
  `_REVENUE_TAGS`, with a scope review per tag, tests first and review. Under ADR-438, each
  series comes from a single tag.
  - `OTHER_REVENUE_TAG` is at least 25% of evaluated issuers;
  - it covers at least 15 issuers;
  - the three most frequent qualifying tags together cover at least 70% of that class, so a
    small tag addition fixes most of it.
- **NOT_WARRANTED** otherwise. Staleness is then mainly inactive filers, or filers without a
  revenue-like tag. ADR-436's guard stays the answer, and no tag is added.

## Limits

- The revenue-like name filter is a heuristic. The tag counts are reported so a reviewer can
  see what qualified.
- `NOT_FILING_NEWER` cannot tell apart a 20-F switch, deregistration, an acquisition or a
  late filer.
- Fetch failures and parser data errors (`KeyError`, `TypeError`, `ValueError`) are reported
  separately and not counted. Any other exception aborts the run.
- There are zero economic trials, returns or gates.
