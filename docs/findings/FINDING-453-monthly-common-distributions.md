# FINDING-453 — Twelve paid amounts, zero confirmed ex-dates

Realty Income's 2024 common distributions reconcile to **$3.1255 per
share**. Every payment month is explicit. None of the twelve rows has
the exact dates needed to attribute income across a sale. Keep them out
of the [entitlement ledger](../adr/ADR-520-dividend-entitlements.md).

## What can be recovered from filings?

The distributions notes report monthly amounts paid per common share.
Read the 2024 column, retaining its four decimal places. Each row below
links the earliest periodic report in this audit covering those months.
The filing date limits when those figures can enter a historical check.

| Payment months in 2024 | USD per common share in month order | Paid year to date | Filing date and accession |
|---|---|---:|---|
| Jan–Mar | 0.2565, 0.2565, 0.2565 | 0.7695 | May 7, 2024 [0000726728-24-000077](https://www.sec.gov/Archives/edgar/data/726728/000072672824000077/o-20240331.htm) |
| Apr–Jun | 0.2570, 0.2570, 0.2625 | 1.5460 | Aug 6, 2024 [0000726728-24-000118](https://www.sec.gov/Archives/edgar/data/726728/000072672824000118/o-20240630.htm) |
| Jul–Sep | 0.2630, 0.2630, 0.2630 | 2.3350 | Nov 5, 2024 [0000726728-24-000130](https://www.sec.gov/Archives/edgar/data/726728/000072672824000130/o-20240930.htm) |
| Oct–Dec | 0.2635, 0.2635, 0.2635 | 3.1255 | Feb 25, 2025 [0000726728-25-000055](https://www.sec.gov/Archives/edgar/data/726728/000072672825000055/o-20241231.htm) |

Each interim sequence matches the same months in the annual note.
The annual discussion rounds to $3.126. The note includes $0.2565
payable at December 2023 and paid in January 2024. The $0.2640 payable
at December 2024 belongs to January 2025. Tax characterization and
declaration-year totals answer different questions.

## Can the missing dates be supplied by current reports?

Screen the [issuer filing index](https://data.sec.gov/submissions/CIK0000726728.json)
for 8-K and 8-K/A filed December 2023 through December 2024 inclusive.
Review the 27 primary documents and eight linked press releases for
monthly declarations and references to ex-dividend, record and payment
dates. No qualifying regular common declaration with exact dates surfaced.
The [August 28 filing](https://www.sec.gov/Archives/edgar/data/726728/000110465924093752/tm2422853d1_8k.htm)
and [amendment](https://www.sec.gov/Archives/edgar/data/726728/000110465924094019/tm2422939d1_8ka.htm)
correct a September record date from the 12th to the 13th for Series A
**preferred** stock. Neither date belongs to the common shares.

In this screen, 12/12 payment months have amounts, 0/12 have verified
exact payment days, 0/12 have record days and 0/12 have ex-days. This
is a retrieval result for the specified documents. It says nothing
about announcements distributed through other channels.

## Decision

Independent review preceded inspection. One issuer chosen for monthly
payments across the US settlement transition. The fixed test required
one regular common USD event per 2024 payment month, explicit dates for
all three fields, and an exact tie to annual paid distributions. Count
amendments once. The date requirement fails. No substitute issuer or
inferred dates. No prices, trading costs, strategy trials, untouched
sample or alpha evidence.

For a future source review, use these amounts only as a cross-check
against independently authorized exchange events. Require share-class
identity and an opening position before the first ex-date, potentially
in 2023. An announced payment day cannot establish account credit.
No change to [ADR-477](../adr/ADR-477-dividends-from-xbrl-per-share-facts.md)
or any frozen study.
