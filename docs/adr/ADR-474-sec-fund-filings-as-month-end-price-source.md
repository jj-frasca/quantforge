# ADR-474: SEC fund filings as a month-end price source for departed index members

- **Status:** Accepted (data source and extraction policy only; no run)
- **Date:** 2026-12-17
- **Deciders:** Autonomous Claude session 414 under standing autonomy
- **Related:** ADR-454 (frozen, unrun), ADR-455/466/467 (membership, registrants, class keys),
  ADR-460 (terminal notices), `docs/evidence/ADR-454/source-audit-departed-prices.md`

## Context

ADR-454 is blocked on prices for S&P 500 members that were later acquired or delisted. Every source
audited so far was a price vendor or a copy of one. Each failed on coverage, cost, or terms that
forbid keeping the data.

Index funds publish the same information in a different form. Each quarter a registered fund files a
schedule listing every holding with its number of shares and its value (Forms N-Q, N-CSR and N-CSRS,
and N-PORT from 2019). Value divided by shares is the price the fund used on the report date. An S&P
500 fund held the departed members while they were members, and total-market funds often held them
after they left the index.

Funds have different fiscal years, so their report dates interleave:

| Report months | Trusts (CIK) |
|---|---|
| Mar, Jun, Sep, Dec | DWS Equity 500 Index Portfolio (888568), Vanguard Index Funds (36405) |
| Jan, Apr, Jul, Oct | Dreyfus Index Funds (857114), Schwab Capital Trust (904333), Federated Index Trust (861469) |
| Feb, May, Aug, Nov | SSGA Funds (826686), Shelton Funds (778206), Fidelity Concord Street Trust (819118) |
| Mar, Jun, Sep, Dec (added 2026-12-17) | T. Rowe Price Index Trust (858581), College Retirement Equities Fund (777535) |

EDGAR metadata lists a filing for every quarter of each cycle from 2011 to 2026.

**Terms.** The SEC states that information on sec.gov "is considered public information and may be
copied or further distributed by users of the web site without the SEC's permission"
(https://www.sec.gov/about/privacy-information, read 2026-12-17). Automated access is limited to 10
requests per second. Unlike the vendor terms that ruled out Tiingo, nothing there forbids retention.

**Pilot, read before this decision.** For the 13 month-ends from 2012-06 to 2013-06, a simple name
match found 455 to 468 of the 500 members of the 2012 snapshot, and 416 to 454 of them in at least
two trusts. At the five calendar quarter-ends, the only price disagreement was one name matched to its
preferred stock. Names that left through a deal stop when they should: Coventry Health Care is last
seen on 2013-04-30. No return, score or portfolio was computed.

## Decision

1. **Source.** The trusts above, read from EDGAR, for report dates from 2011-06-01 to 2026-06-30. No
   later date is read, so nothing here can touch the sealed cohorts.
2. **A mark** is value / shares for one common-stock holding. Its rounding band follows from half a
   unit in each published number. A holding whose band is wider than 0.5 % of its price is not used.
3. **Units.** Values are printed in dollars or in thousands, sometimes both in one document. The
   unit of a row is inferred from the median implied price of its neighbouring rows, never from the
   row alone. A row whose neighbourhood fits neither unit is not used, which also excludes bond schedules.
4. **Two families must agree.** A mark is admitted only if holdings from at least two different fund
   families agree within their rounding bands plus one cent, because funds may use the official or the
   consolidated close. The admitted value is the one with the narrowest band.
   One family alone is reported as `single_family`. Two different values that each have two
   families are a `conflict`. Neither is admitted, and nothing chooses between them.
   - This is also the date check. A feeder fund's filing can contain its master fund's report for a
     different date. The SSGA filing for 2012-08-31 contains a schedule dated 2011-12-31, which lists
     Goodrich, Sara Lee and Progress Energy after they had left. One family cannot confirm itself.
5. **Identity.** A holding is matched to a share class (ADR-467 key) through a committed table of
   issuer names, each with the years in which it applies. Matching is exact after normalisation. A
   name that fits two classes on one date is refused. CUSIPs in N-PORT are licensed identifiers: they
   may be used while matching but are never committed.
6. **Dates.** A month-end mark is the last session on or before the report date.
7. **Absence proves nothing.** A missing mark is a missing price. Only ADR-460's reviewed evidence
   can say that a class stopped trading.

## Revision after review (2026-12-17, QF-ADR474-PRICE-QA-01)

An outside review of the first version found ways in which agreement between two families could admit a
wrong price. The rules are now stricter, and all are tested:

8. **A holding must sit among holdings priced for the same month.** For each row, at least 10 of the 50
   rows printed around it must have a corroborated price, and at least 80 % of those must match it.
   Otherwise the row is dropped. This rejects a whole schedule that has another date or was read in the
   wrong unit, including when two families carry the same old schedule. It tests the prices, not the
   date printed in a heading, so a schedule whose prices all match is accepted even if its heading is
   wrong.
9. **Every pair of supported values must agree.** A value in the middle no longer joins two values that
   disagree with each other.
10. **Two ISINs for one class in one month are a `conflict`.**
11. **Agreement is corroboration, not independence.** Two funds can buy prices from the same service. A
    mark is a valuation, not a price at which anyone could trade.

## Second revision (2026-12-17, session #415)

Members that had just left the index often had a June price from one family only, because the S&P 500
funds had sold them and only Vanguard's total-market fund still reported them. Two more total-market
trusts with quarter-end reports were added (table above). With them, three corrections were needed:

12. **Names are dated.** Issuer aliases now end when a reused name passes to another company: Alcoa
    (2016-10), Gannett (2015-05), and Arconic (2020-03, when the separated company took the name).
    Amazon's name had been ended at 2021-06 by mistake, which left five memberships without prices; a
    test now requires every class in the 2026 snapshot to have a name in each month it is held.
    `graham` was removed; it was Graham Corp, not Graham Holdings. Comcast is class A until 2015-12.
13. **A printed class letter outranks a bare name.** If the bare-name rows of a class make its month a
    `conflict` while the lettered rows alone admit a mark, the lettered mark is used.
14. **Two values within 0.02 % are the same close.** Some filers truncate instead of rounding, and land
    just outside their band. This applies to the conflict test only; admission still needs bands to agree.

No admitted price moved by more than 0.004 % (a narrower band was chosen). Four months that were
admitted before are now `conflict`, because a CREF account prints a slightly different value for the
same holding: Equifax 2012-09, Estee Lauder 2011-12, Transocean 2014-12 and BorgWarner 2019-12. They are
left as conflicts rather than resolved by a new rule. (BorgWarner was admitted by the third revision.)

Not adopted: parsing the date and unit printed above each schedule. Layouts differ by filer and year,
and rule 8 tests the same thing on the numbers themselves. The remaining risk is a month in which most
of the corroborated prices are wrong in the same way. The check against yfinance in
`docs/evidence/ADR-474/coverage.md` found no such month.

## Third revision (2026-12-18, session #416)

Terminal values (ADR-478) exposed June gaps in classes that kept trading. Three causes, one rule:

15. **A row too coarse to price is no evidence of a second class.** Bare-name rows of one document are
    treated as ambiguous when they disagree. A small holding printed in thousands can give a price
    whose rounding band is wider than rule 6 allows (Newell 2018-06: 24.39 +/- 1.39 beside 25.79), and
    it made the whole report unusable. The ambiguity test now ignores the rows that `admit_mark` ignores.
16. **Aliases.** A cancelled class kept Warner Bros. Discovery's name for 2022-04 to 2022-06 (class C),
    so every bare WBD row fitted two classes; it was removed, and a test refuses a bare name that
    shares its months with another class. Funds still printed Wyndham Worldwide and Apollo Group at the
    first June after their renames, so those names now run to 2018-06 and 2014-06.

Effect: seven months gained a mark (WBD 2022-04 to 06, Newell 2018-06, Wyndham 2018-06, Apollo 2014-06,
BorgWarner 2019-12); 47 marks gained a corroborating family; no admitted price moved by more than
0.0014 %. FMC Technologies 2019-03 and 2019-06 lost TIAA as a family, because a coarse row had hidden
two different values in its report; their prices are unchanged.

## Fourth revision (2026-12-29, session #460)

17. **Old Chubb no longer has a price for January 2016.** ACE closed its purchase of Chubb on 2016-01-15
    and took the name, so the funds' "Chubb" at that month's end is ACE's share ($113.07). The alias gave
    it to old Chubb. The name now passes to ACE in 2016-01, and a test refuses any month-end price dated
    after a class ended. The old table broke that rule only here.

The month was rebuilt from its three filings, downloaded again. With the old aliases all 490 marks of that month came out
as committed, and the correction moves this one mark and nothing else. The SEC now adds a script to
these pages when it serves them, so their SHA-256 values no longer match `filings.json.gz`. How it was found:
[FINDING-572](../findings/FINDING-572-departed-prices-confirmed.md).

## What this ADR does NOT do

- **It does not unblock ADR-454.** That protocol requires daily adjusted closes and is frozen. These
  are unadjusted month-end prices. ADR-454 is not edited, reinterpreted or run.
- It does not supply dividends, splits, trading volume or the value received when a class ended. A
  return needs the first two, and a departed member needs the last.
- It does not authorise a portfolio. ADR-454's rule for data builders still holds: nobody forms a
  portfolio sorted on a fundamental from these data before a registered run.
- A successor protocol that uses monthly data needs its own pre-registration and blind review.

## Alternatives considered

- **One fund per date.** Simpler, but the SSGA case shows it would admit prices that are eight months
  old, with no sign of an error.
- **Check dates and units against yfinance.** It works for surviving members, but it makes a vendor
  series the judge of an independent source. It is better kept as a separate accuracy check.
- **Read dates and units from table headings.** Layouts differ by filer and year, and a missed heading
  fails silently.
- **Use only N-PORT.** It is structured, but it starts in 2019 and would lose most of the window.

## Consequences

- A monthly price path for departed members is possible at no cost and with evidence that can be
  published. Coverage of the full window is in `docs/evidence/ADR-474/coverage.md`.
- Report dates are month-ends, so moves inside a month are not visible. Daily volatility and drawdown
  cannot be computed from this source.

## How to reverse

Delete the extraction module, its tests and its committed tables. Nothing else depends on them.
