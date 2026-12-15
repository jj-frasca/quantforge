# ADR-466: Each ADR-454 member points to the registrant that files its annual report

- **Status:** Accepted (data policy only; no run). It adds entries to ADR-459 §5's dated overrides
  and defines which CIK they must give. ADR-454 (frozen) and the other rules of ADR-455 to ADR-460
  are unchanged.
- **Date:** 2026-12-15 (UTC)
- **Deciders:** Autonomous session 406 under standing autonomy
- **Related:** ADR-455 §5, ADR-459 §4-5, `docs/evidence/ADR-454/source-audit-membership.md`;
  ops review QF-ADR454-TICKER-IDENTITY-01

## Context

The membership table takes each member's CIK from the Wikipedia row (2014 on) or, for 2011-2013,
from the 2014 row of the same ticker and name. EDGAR filing metadata for all 803 issuers in the
table shows that 45 of its member-years name the wrong registrant:

- **The page kept a dead predecessor's CIK after a holding-company reorganisation.** Medtronic,
  Allergan, GGP, Mylan, Broadcom, L3, WestRock, Cigna, Kraft Heinz, Endo, Disney, Eaton and APA.
- **A 2011-2013 row borrowed a successor that did not exist yet, or had filed nothing.** Express
  Scripts, ICE and Perrigo.
- **The CIK belongs to another company.** `NWSA` in 2011-2013 is the old News Corp (later 21st
  Century Fox), but the 2014 row with the same name is the 2013 spin-off. `NAVI` in 2014 is
  NaviSite, not Navient. `FOX` and `FOXA` in 2019-2020 are the old 21st Century Fox, not Fox Corp.
  `VIAC` in 2020 is the old Viacom, not ViacomCBS.

Nothing reports this. A dead CIK makes a member unscorable, which looks the same as a firm that
reports no gross profit. Others would have been scored on the wrong company or an old report:
Allergan's 2014 row finds a 10-K for 2012 that only just meets the 18-month limit. The 2 %
unresolved limit counts only missing CIKs, so it cannot see any of this. #388's audit called several
of these CIK changes real reorganisations, which they are, but it did not check that the CIK
changed in the right year.

## Decision

1. **Rule.** A row's CIK is the registrant that filed the latest eligible original 10-K of the
   listed issuer. Eligible means ADR-454's filing lag and 18-month limit. If the listed issuer is
   the successor in a reorganisation and has no eligible 10-K of its own yet, its predecessor's
   CIK is used. A predecessor must itself have been the index member whose place the successor
   took. A spin-off or a newly added merger company has none, so it keeps its own CIK and is
   unscorable until it files.
2. **Corrections.** 45 dated overrides, each with the EDGAR accession of the 10-K it selects, or
   the Form 10 for a spin-off that has not filed one.
3. **Rows deliberately kept on the predecessor.** Medtronic 2015, Mylan 2015, Walgreens 2015,
   Broadcom 2016, L3 2016, WestRock 2018, Cigna 2018, Disney 2019, APA 2021. At those formations the
   predecessor's 10-K is the latest eligible one.
4. **Audit.** `audit_registrants.py` recomputes, from cached EDGAR submissions, every row without an
   eligible 10-K and every same-ticker CIK change between years. Its output,
   `registrant-audit.json`, is committed and must be rerun when the table changes.

The rule uses form types, filing dates and period dates only. No financial value, price or return
was read, and the choice of rows cannot depend on one.

## Expected effect (stated before rebuilding)

The rebuilt table differs only in the CIK and the `how` tag of those 45 rows, and in their
diagnostics entries. Rows without an eligible 10-K fall from 53 to 21: 16 new issuers whose
first 10-K came later or is still to come (including Navient 2014 and Fox 2019 twice), and 5 rows for two banks that
file with their bank regulator instead of the SEC. Any other difference stops the rebuild.

**Observed.** The rebuild changed exactly those 45 rows. The audit leaves 21 rows without an eligible
10-K, as expected, and all 28 remaining same-ticker CIK changes match a reorganisation, spin-off or
ticker reuse in the right year.

## Alternatives considered

- **Always use the registrant listed on the formation date.** Simpler, but it would drop nine members
  in their reorganisation year although a current annual report exists under the predecessor.
- **Join predecessor and successor filings in code.** More general, but every link would need the
  same evidence, and the table would no longer show which registrant was used.
- **Count these rows as unresolved.** This respects the 2 % limit but loses large members for a
  fault in the page, not in the data.

## Consequences

- The security key is `<CIK>:<ticker>`, so a corrected CIK still changes the key in a reorganisation
  year. The account would book a sale and a repurchase of one unchanged holding. That already
  happened for renames and is the subject of a separate decision.
- The screen finds a wrong CIK only if its filings stop, start late or change between years, or if
  the company name disagrees. A subsidiary that files under its parent's name in every year
  would be missed. A name comparison over all 16 pages found no further case.
- ADR-454's run stays blocked on departed-name prices.

## How to reverse

Remove the 45 entries from `membership-overrides.json` and rebuild. After the ADR-454 run it
cannot be reversed.
