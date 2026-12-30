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

## Eaton and Dana before launch

The December 30, 2026 UTC scan from November 30 found Mobility (USA)
Corp among registrations and no Eaton parent offer in the results.
**There is no entry in the forward list.** The [November 30 amendment](https://www.sec.gov/Archives/edgar/data/2142558/000119312526482144/d128758ds4a.htm)
is preliminary. If Eaton proceeds, check the original Schedule TO-I and
the final prospectus against these terms. A distribution to all holders
alone would not qualify.

- **Who qualifies.** Under the proration section, 99 shares qualify only
  if the beneficial holder owns fewer than 100, tenders all and requests
  odd-lot treatment through the form or intermediary. Eaton 401(k) Savings
  Plans shares are excluded from the preference. No earlier ownership date
  was identified for the tender itself. A clean-up distribution record
  date serves a different purpose.
- **Which shares to track.** Eaton holders would receive Mobility (SpinCo)
  common stock. Existing Dana shares would separately convert into SpinCo
  shares, expected one for one. SpinCo would take the Dana name and DAN
  ticker. Verify the post-merger issuer and effective date before matching
  the sale quote. Use the final SpinCo shares per accepted Eaton share.
  Neither the Dana conversion nor the offer cap supplies that number.
- **What delivery proves.** The guaranteed delivery section requires the
  agent to receive notice before expiration through an eligible institution.
  The follow-up deadline runs to the second NYSE trading day after notice
  execution. This concerns delivery of Eaton shares into the tender.
  It does not establish the broker's instruction cutoff or a saleable
  SpinCo balance five sessions after expiry. The agent pools and sells
  Eaton holders' fractions separately, net of applicable fees and withholding.

These are checks for the existing rule. No exchange ratio, sale date or
price has been inferred from the registration.
