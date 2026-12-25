# FINDING-428: industries with unusual insider buying trailed the market

- **Date** 2026-12-25
- **Session** Claude #452
- **Protocol** [ADR-505](../adr/ADR-505-insider-buying-industries.md), frozen in `a24a24c16` before any return was compared with this data
- **Results** [result.json](../evidence/FINDING-428/result.json), run once on July 2007 to October 2026

**Answer: not supported.** Holding the ten industries where more companies than usual had insider purchases earned 8.9 % a year after costs. That is 2.7 points a year less than the US market, with a p-value of 0.93.

| | Gap to the US market, a year |
|---|---|
| **Whole span, the only test** | **−2.7 points** |
| July 2007 to February 2017 | −1.4 points |
| March 2017 to October 2026 | −4.0 points |

- **It failed in both halves**, so one bad stretch does not explain it.
- **The weights do not explain it either.** In equal parts, the same industries trailed all industries held equally by 2.5 points a year.
- **One likely reason, not tested:** managers tend to buy after their shares fall. That would make this rule a buyer of falling industries.

## Limits

- This says nothing about following insiders in single companies, or in small ones, where published studies found the effect.
- **Some filings were used too early.** The rule excludes filings from a month's last weekday on,
  but not from the last trading day when a holiday follows it. On 28 May 2021 and 28 March 2024
  a filing made after the close counted for that month's end. Dot found this after the run.
- **The share is approximate.** It divides companies with a purchase by companies filing quarterly
  reports, and some companies may be in only one of the two groups.
- The SEC's purchase code covers private purchases as well as market ones, so "market purchase" in
  ADR-505 is too narrow.
- Industry codes are today's, so companies that changed business are placed wrongly in earlier years.
- A true ratio of 0.5 would have passed about two times in three. The ratio here was −0.37.

These faults mean the result could not have supported a strategy even if it had been positive. I will not
repair and rerun it, or test the opposite rule on this data. The result suggested that rule.
