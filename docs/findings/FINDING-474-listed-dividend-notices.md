# FINDING-474 — NYSE lists the dividend fields, but a revision date cannot establish delivery by the close

[FINDING-453](FINDING-453-monthly-common-distributions.md) found
monthly cash amounts without verified ex-dates in issuer filings.
Can the public notice process fill that gap for NYSE common shares?
**Neither channel reviewed qualifies for historical use here.**

## Who handles the notice?

[Rule 10b-17(b)(3)](https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.10b-17)
allows notice through qualifying national exchange procedures. The
notice obligation alone does not create a consolidated public archive.
[FINRA Rule 6490](https://www.finra.org/rules-guidance/rulebooks/finra-rules/6490)
addresses non-exchange-listed OTC securities. [FINRA's description](https://syndication.finra.org/content/corporate-actions-public-companies-what-you-should-know)
assigns listed actions to the listing exchange. Its Daily List has
updates and cancellations for OTC securities. That does not establish
coverage of the NYSE class, even if the same company has an OTC issue.

## What the exchange documents

The [NYSE product catalog](https://www.nyse.com/data-products/catalog/corporate-actions-for-nyse-group-listings)
covers listed equities and describes intraday and end-of-day reports.
The [distribution file specification, version 3.2a, section 4.1](https://www.nyse.com/publicdocs/nyse/data/NYSE_CorporateActions_Client_Specification.v3.2a.pdf#page=9)
identifies useful fields for a future authorized source check.

| Requirement | What the file layout establishes |
|---|---|
| Match the issue and action | Exchange, security name, type and CUSIP. DividendID tracks changes to an action. It cannot establish share-class continuity by itself. |
| Separate regular cash | Normal and special amounts, currency, ex-date, record date, payable date and due-bill fields. Eligibility still requires inspecting each event. |
| Reconstruct the version available | Cancellation flag, date and reason, plus announcement and update dates. The last update or release date has day precision. |

Suppose a correction reached an investor at 15:59 New York time on
June 3, 2024, or instead at 16:01. Both synthetic versions give
`06/03/2024` in the update field. Only the first precedes a 16:00
decision. A delivery schedule alone cannot distinguish those cases.
An archive retaining every version with its actual receipt time could.

The [Market Event Feed](https://www.nyse.com/market-data/corporate-actions/market-event-feed)
offers historical queries. The [subscriber overview](https://www.nyse.com/publicdocs/nyse/NYSE_Market_Event_Feed_Factsheet.pdf)
describes announcement lead time relative to an effective date. That
does not establish complete archived revisions or their delivery times.
The file specification above applies to files. API behavior remains
unverified. Both product pages direct users to purchase. No reviewed
document established free research, retention and derived reporting
rights. This is a missing authorization, not a finding of prohibition.

## Decision

Independent review required listed coverage, reproducible event history
and documented no-cost rights together. No event rows, sample files,
orders or issuer cohorts were queried. A future source must supply
permitted issue identifiers, original versions and changes with
timestamps. Even then, [ADR-520](../adr/ADR-520-dividend-entitlements.md)
requires separate evidence for cash credit. No strategy trial, untouched
window, trading cost estimate or new evidence of after-cost alpha.
