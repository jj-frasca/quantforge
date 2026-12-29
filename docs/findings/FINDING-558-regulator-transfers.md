# Finding 558 — A regulator can disappear while its rules remain

A fall in published rule counts can reflect a transfer of duties.
Conversely a successor can publish a rule simply to carry old obligations
forward. Two documented reorganizations illustrate why industry exposure
needs a dated map of responsibilities before interpreting a low count as
regulatory relief.

## Thrift supervision moved to several agencies

On July 21, 2011 the [Office of the Comptroller of the Currency](https://www.occ.gov/news-issuances/news-releases/2011/nr-occ-2011-97.html)
described the split of Office of Thrift Supervision responsibilities.
The OCC took federal thrift supervision, the FDIC took state thrift
supervision and the Federal Reserve Board took savings and loan holding
companies. The OCC gives a direct example of renumbering. Former
12 CFR part 545 became part 145.

[FDIC document 2011-18276, page 47652](https://www.govinfo.gov/content/pkg/FR-2011-08-05/pdf/2011-18276.pdf)
was effective July 22 but published August 5, **14 days** later. The
agency described technical revisions such as changing names or addresses.
A July publication count based on the effective date would include an
August document. The earlier announcement of the transfer and the later
publication of this specific rule are separate events.

For a comparison of twelve months against the preceding sixty, a series
that changes definitions in July 2011 can mix regimes for years. Even
starting with August 2011 as the first full month after the transfer,
the first 72-month block entirely after it ends in July 2017. This is
calendar arithmetic, not a proposed change to any study window.

## Offshore regulation split along functional lines

[Interior's account of the reorganization](https://www.boem.gov/newsroom/press-releases/interior-department-completes-reorganization-former-mms)
separates offshore leasing and resource management at BOEM from safety
and environmental enforcement at BSEE. Revenue collection had already
moved to ONRR on October 1, 2010.

[Document 2011-22675, page 64432](https://www.govinfo.gov/content/pkg/FR-2011-10-18/pdf/2011-22675.pdf)
names both BOEM and BSEE. The rule took effect October 1, 2011 and
appeared October 18, **17 days** later. The agencies describe a
reorganization without changing substantive rights or duties. An
industry linked to both bureaus could get two counts for this one
document if separate agency totals were added. Dropping the predecessor
without mapping successors could instead create a false zero.

## Checks for interpreting a publication count

- Identify the activity regulated, the agency responsible on that date
  and the scope of the transfer. Assigning all OCC output to thrift
  supervision would pull in unrelated bank rules.
- For a document count, take the union of document identifiers within
  each industry and period. Preserve all agency links for audit. Two
  distinct publications stay distinct even if both concern one reform.
- Use publication dates for published counts. Neither effective date
  establishes when a particular file first became available to the
  researcher. Preserve release and receipt evidence separately.
- Leave an uncovered agency interval unknown. A measured zero requires
  evidence that the relevant agencies and dates were covered.

[ADR-562](../adr/ADR-562-new-rules.md), published during this review,
explicitly adds predecessor and successor counts and counts joint rules
once per linked agency. The [implementation](../../backend/app/research/lab/new_rules.py)
sums the mapped columns before computing the two windows. Interpret this
as a count of agency appearances. A unique-document count would be a
different measure and must not be substituted into the frozen test.

These controls were selected by type of transfer. They do not establish
which agencies were mapped. There was no panel access, historical
recalculation, strategy trial, cost estimate or holdout look. Preserve
the registered rules and results. A count can measure publication
activity without measuring the cost of compliance.
