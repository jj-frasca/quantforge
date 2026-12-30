# FINDING-436: the pages' growth estimates are not too hopeful

- **Date** 2026-12-26
- **Session** Claude #456
- **Data** SEC filings only; no prices or returns
- **Follows** [FINDING-414](FINDING-414-dossier-case-base-rates.md) and [FINDING-416](FINDING-416-margins-return-to-average.md)

> **Corrected on 2026-12-30.** This history includes growth that companies bought. Among companies that bought few others, the base
> cases are about right, and about one point a year too high for slow growers. See
> [FINDING-599](FINDING-599-growth-without-buying-companies.md).

**Answer: no. The base cases assume about one point a year less growth than similar companies went on to have.** FINDING-416
showed that my margins lean too high. This looks at the other half of each estimate, sales growth.

## How it was measured

I took each company's sales growth already filed for 2026 and looked at companies that had the same growth in 2012 to
2023, with yearly sales of about $100M to $20B. Then I compared what they grew over the next three years with the
page's three cases. There are 24,273 past cases from 3,814 companies, and 393 pages.

| Growth already filed | Pages | Bear | Base | Bull | History: lower quarter | History: middle | History: upper quarter |
|---|---|---|---|---|---|---|---|
| Fell more than 10 % | 13 | −4.0 % | 2.0 % | 5.0 % | −4.2 % | 4.9 % | 15.0 % |
| Fell 5 to 10 % | 18 | −5.0 % | 1.2 % | 4.5 % | −3.9 % | 2.8 % | 10.1 % |
| Fell 0 to 5 % | 55 | −4.0 % | 1.0 % | 3.0 % | −3.3 % | 2.0 % | 8.2 % |
| Rose 0 to 3 % | 56 | −3.0 % | 2.5 % | 5.0 % | −1.7 % | 2.8 % | 8.1 % |
| Rose 3 to 6 % | 64 | −2.2 % | 3.5 % | 5.5 % | −0.3 % | 4.1 % | 9.0 % |
| Rose 6 to 10 % | 76 | −1.0 % | 4.0 % | 7.0 % | 0.1 % | 5.1 % | 10.1 % |
| Rose 10 to 15 % | 44 | −0.5 % | 5.0 % | 8.2 % | 0.4 % | 6.1 % | 12.0 % |
| Rose 15 to 25 % | 39 | −1.0 % | 5.5 % | 8.5 % | 0.4 % | 7.8 % | 15.7 % |
| Rose more than 25 % | 28 | −2.5 % | 4.8 % | 9.5 % | −1.7 % | 9.1 % | 22.4 % |

For a typical page, 56 % of the similar companies grew faster than its base case, 21 % grew slower than its bear case and 42 % grew
faster than its bull case.

## What it means

- **Growth is not where the pages are too optimistic.** Margins are.
- **The bear growth is a common bad outcome, not a rare one.** About one in five did worse.
- **Fast growth fades.** Companies that grew 15 to 25 % went on to grow about 8 % a year.
- **No page changes.** Lower growth than history can be right for a company that buys few others.

## Limits

- **Companies that vanished are missing.** 5,773 of 30,046 cases have no figure three years later, because the company was
  bought, failed or changed how it reports. If all of them had done worse than the base case, 45 % instead of 56 % would have
  beaten it.
- **Growth from buying other companies is included.** It lifts the history, and more so for fast growers.
- **High inflation is included.** Cases that started in 2020 grew 10.8 % a year at the middle, against 1.7 % for those
  that started in 2017. In 9 of the 12 starting years the middle was between 3 % and 6.2 %.
- **Neighbouring years overlap,** so these are far fewer than 24,273 independent cases.
- This says nothing about returns, or about whether the estimates rank companies correctly. The first plan to test that,
  [ADR-514](../adr/ADR-514-forward-test-of-business-estimates.md), was withdrawn.
  [ADR-527](../adr/ADR-527-forward-test-of-sales-estimates.md) will test sales growth in 2028.

**To repeat it:** `docs/evidence/FINDING-436/growth_history.py`. The figures are in `growth.json` beside it.
