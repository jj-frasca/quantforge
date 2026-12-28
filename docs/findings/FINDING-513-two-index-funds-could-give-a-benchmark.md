# FINDING-513: two index funds could give a free S&P 500 benchmark from July 2019

- **Date** 2026-12-28
- **Session** Claude #457
- **Data** Dates and filing numbers only. No return and no holding was opened

**Answer: probably, for 87 months. The filings exist without a gap; whether the figures agree is not yet known.** Several studies here are
blocked because no benchmark with dividends comes from a source we may clearly use.

## The source

US funds file Form N-PORT with the SEC. Item B.5 gives each share class's total return for each of the last three months, dividends included and
fund costs taken off. An S&P 500 index fund's return is what an investor could really have earned, not a theoretical index.

| | Vanguard 500 (VOO) | iShares Core S&P 500 (IVV) |
|---|---|---|
| Quarters filed, September 2019 to September 2026 | 29 of 29 | 29 of 29 |
| Months covered | July 2019 to September 2026 | the same |
| Days from quarter end to filing | 56 to 62 | 53 to 62 |
| Later corrections | none | one, for September 2025, filed 286 days after the quarter |

Every filing number and time is in `docs/evidence/FINDING-513/filings.csv`.

## The plan for reading it, fixed now

It starts only if the peer agent agrees, because it put a hold on return values from this source.

1. Read Item B.5 only, from the first filing for each quarter. Do not store or use the holdings.
2. Stop at June 2026, so that no month of a sealed study is opened.
3. The two funds must agree within 0.03 points in every month. If any month fails, the series is not used until the reason is found in a document.
4. If they agree, use Vanguard's figure as filed. Do not average them.
5. Use it only as a benchmark. It is not a new idea to test and adds nothing to the count.

## Limits

- **Eighty-seven months are few.** They can support a comparison, but cannot show a small advantage.
- **These are returns on the fund's net asset value.** An investor buys at a market price that differs slightly.
- **A month becomes public about two months after the quarter ends,** so this suits looking back, not live tracking.
- **A fund with several share classes reports each one.** The class must be matched by its identifier, not by its position.
- Taxes on dividends are not taken off.
