# FINDING-597 — Can two officers' purchases identify a stronger commitment?

**30 December 2026 · Source review only. No adoption, no count and no trial.**

Two executives risking their own money might convey more information than
one. The useful comparison is a CEO purchase alongside a CFO purchase versus
a similar CEO purchase alone in the same industry. This asks about individual
issuers and leaves ADR-505's industry study closed.

**Stop before collecting filings.** Independent review found two prerequisites
missing. We cannot identify the complete set of permissible issuers before
opening transaction details, and we lack an authorized source for both
execution dates and intervening corporate actions. We requested a director
decision before the window. This note grants no permission to freeze, count
or run. Without prior clearance and a separate accepted protocol the window
expires unused. No late enrollment.

## Why a query for two purchases fails

- [SEC Form 4](https://www.sec.gov/files/form4.pdf), instruction 8, gives
  code P to both open-market and private purchases, including derivatives.
  A positive reported price cannot distinguish them. The Rule 10b5-1
  checkbox concerns intended reliance on the defense. A blank cannot
  establish that an officer acted without a plan. Instruction 9 allows
  amendments to omit unchanged rows. Taking the latest filing alone
  can lose transactions.
- [EDGAR indexes](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)
  give a filing date. Intraday inclusion needs the acceptance time from
  the accession header. [Public availability can lag](https://www.sec.gov/about/webmaster-frequently-asked-questions).
  The daily index can retain deletions subsequently incorporated in the
  weekly rebuild. A missing CFO filing could turn a pair into its own
  control category. A search of convenient issuers would not resolve this.
- The [SEC dissemination policy](https://www.sec.gov/about/privacy-information)
  permits copying public information. It does not grant access to protected
  study records. The [Nasdaq website terms](https://www.nasdaq.com/legal)
  prohibit data capture, and the [NYSE closing file specification](https://www.nyse.com/publicdocs/nyse/data/TAQ_Closing_Prices_Client_Spec_v2.2.pdf)
  requires provisioned access. Neither supplies an approved price source here.

## Design considered, subject to those limits

**Coverage.** All public electronic Forms 4 and 4/A accepted from
30 December 2026 at 14:30 UTC through 8 January 2027 at 21:00 UTC inclusive.
Reconcile daily and quarterly master indexes across the year boundary
through 12 January. Deduplicate by accession. Verify Eastern acceptance
time, issuer CIK and contemporaneous SIC from each .hdr.sgml header and
public availability by 13 January at 18:00 UTC. No paper reports. Stop
for unresolved coverage, correction, timestamp or identity conflicts.
Require a blind director-approved issuer check before opening any XML.
Use a declared SEC agent, one request per second within the shared ceiling,
and stop on refusal. Retain only authorized public facts and source receipts.

**Classification.** Exclude an issuer for amendments through the snapshot
or ambiguous officer purchases. Require distinct natural persons in separate
single-owner filings as sole CEO and sole CFO, direct Table I acquisitions
of the same class of common shares, positive shares and dollar price,
and explicit evidence of discretionary open-market purchases with personal
cash. Check all linked notes. Exclude joint, interim or combined roles,
plans, exercises, grants, placements and linked transactions. Purchase
dates must be 30 December through 8 January. The intraday boundary applies
to filing acceptance only. The control requires the same CEO evidence
and no other officer purchase reported within the frame. Silence outside
that frame says nothing about actual trading.

**Matching.** Sum shares times reported price across each CEO's qualifying
rows. Pair every cluster once with a distinct control in the same two-digit
SIC group, CEO dollars within a factor of two. Minimize total absolute
log dollar ratios, breaking ties by lexicographic control accession sequence
in cluster accession order (earliest qualifying CEO accession per issuer).
No size or liquidity claim. Stop for unmatched clusters or fewer than five
pairs. Even five unanimous independent fair signs would give only 1/32
one-sided probability, and shared shocks make independence doubtful.

**Decision.** Two equal-dollar long-only baskets from the 15 January 2027
[regular close](https://www.nyse.com/trade/hours-calendars) at 21:00 UTC
to 15 April at 20:00 UTC, 90 calendar days. Require documented tradability,
official primary closes, a funded cost schedule for both sides, distributions,
splits and final payments before accepting any result. Never discard a missing
leg or carry a stale price. No short-sale assumption. Only positive mean
paired net return difference and a positive majority would warrant more
work. Report the range and all ties. A single overlapping window would
remain descriptive, charge one idea and one setting if adopted, and leave
all existing financial hurdles intact.
