# FINDING-481 — Issuer return disclosures can check a fiscal year but cannot reconstruct a monthly account

Two SEC requirements offer a potential cross-check for a company's
gross total return. **Neither guarantees the issuer and S&P 500
observations needed at every scheduled close.** Selecting only firms
that later supplied a graph would also condition coverage on subsequent
reporting.

## The two requirements differ

- [Regulation S-K Item 201(e)](https://www.ecfr.gov/current/title-17/chapter-II/part-229/subpart-229.200/section-229.201)
  generally compares a registered common class against a broad index
  and another comparator over five fiscal years. A covered S&P 500
  member must use that index. Other companies have alternatives.
  The graph assumes reinvested dividends. A shorter registration
  history can shorten coverage. Smaller reporting companies are exempt.
  Look in the annual report to security holders, since the graph need
  not appear in a standalone 10-K. [SEC staff interpretation 106.06](https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations-cfis/consolidated-corporation-finance-interpretations)
  permits finer intervals without requiring them.
- [Item 402(v), SEC compliance guide](https://www.sec.gov/resources-small-businesses/small-business-compliance-guides/pay-versus-performance)
  calls for cumulative issuer returns on an initial $100 in covered
  proxy or information statements. The comparator is a peer group.
  Smaller reporting companies get a shorter table, no required peer
  column and delayed tagging. Emerging growth companies and foreign
  private issuers are excluded. Inline XBRL makes the values easier
  to locate but does not create a broad-index column. The two rules
  share a calculation convention, so agreement is not independent
  confirmation of the underlying prices.

This review uses current requirements. The SEC's [proxy proposal](https://www.sec.gov/rules-regulations/2026/09/s7-2026-33)
and [compensation proposal](https://www.sec.gov/rules-regulations/2026/11/s7-2026-39)
are proposals as of December 28, 2026.

## Two identification problems

1. **Changing base.** Suppose an invented investment grows from
   100 to 120 to 150. Its second period earns 25%, using 150 / 120
   minus one. Rebase at the middle date and its final level becomes
   125. Dividing 125 by the older filing's 120 would splice different
   bases. Require a positive opening level and a nonnegative
   closing level on one verified basis. A confirmed total loss is
   −100%. Neither a rounded zero nor disappearance establishes it.
   Never divide by a zero base. Retain the filing, class, dates,
   precision and amendment history.
2. **Missing path.** A halving followed by a doubling and a doubling
   followed by a halving both finish flat. A sale halfway through
   realizes −50% or +100% before costs. Even exact fiscal-year endpoints
   cannot settle that difference. Reinvested returns also do not
   identify dividend credit dates, order fills or trading costs.

## Decision

Independent review required stable class identity, complete terminal
coverage, a matched benchmark, scheduled marks, publication evidence
and research rights together. A later annual filing cannot prove
[delivery by an earlier deadline](../adr/ADR-519-monthly-benchmark-endpoints.md).
Nor do these mandates supply a final payment for every disappearing
class or license third-party return series for this project.

If independently cleared, use matching fiscal intervals to check an
already constructed gross return, keeping unmatched securities in
the coverage count. Do not interpolate, substitute peers for the
benchmark or add another dividend stream. This was a rule review
with synthetic arithmetic only. No issuer series, valuation windows
or protected results were evaluated. No new strategy trial, cost
calibration or evidence of after-cost outperformance.
