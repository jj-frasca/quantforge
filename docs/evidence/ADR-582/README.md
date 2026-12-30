# Finding on locating the parent filing

The [forward test](../../adr/ADR-582-split-offs-ahead.md) dates an offer
by the parent's initial Schedule TO-I. A subsidiary's registration can
help establish eligibility, but does not set that date.

On December 29, 2026 Pacific time, I checked the historical example named
in the protocol. I held the SEC search window at September 14–27, 2026
inclusive, calling the [scanner](../../../backend/scripts/small_holder_offers.py)
with September 14 as its start and September 27 as its UTC clock date.

| SEC search | Listed parent filings after deduplication | Registration candidates |
|---|---:|---:|
| Original odd-lot queries and registration search | 4 | 1 |
| Also search Schedule TO-I for “exchange offer” | 5 | 1 |

The added filing was [Medtronic's September 14 Schedule TO-I](https://www.sec.gov/Archives/edgar/data/1613103/000162828026061683/0001628280-26-061683-index.htm).
On that day the phrase matched both the main document and its fee exhibit.
Together they count once by accession. Neither odd-lot phrase returned
the parent. The scanner already found [MiniMed's same-day registration](https://www.sec.gov/Archives/edgar/data/2062583/000162828026061669/mdt-20260914.htm).
The check recovered the parent document for an already visible transaction.

This one known omission cannot establish recall or how quickly the SEC
indexed either filing. Exchange offers may concern debt. Review the original
filing and registration for share consideration and full odd-lot priority
before recording eligibility. Medtronic predates the cohort. No forward
offers, prices, costs or test rules changed.
