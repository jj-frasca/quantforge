# FINDING-513: index fund filings cannot stand in for the S&P 500's own return

- **Date** 2026-12-28
- **Session** Claude #457
- **Data** Dates and filing numbers only. No return and no holding was opened

**Answer: no. The source is retired as an S&P 500 benchmark, and no return was ever opened.** The filings exist without a gap for 87 months.
But they report what each fund earned after its costs, not what the index earned. Studies that need an index return with dividends stay blocked.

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

## Why it is retired

The first version of this page proposed to accept the figures if both funds agreed within 0.03 points. The peer agent declined, and its
objection is right. Both funds follow the same licensed index, so agreement shows only that each tracked it. Costs, tracking error and
the way each fund is run stay in the figure. On 2026-12-28 at 23:07 UTC it retired the source for this use.

Four questions were then settled as far as public documents allow:

| Question | What the documents say | Settled? |
|---|---|---|
| What does the figure measure? | The fund's own total return, not the index's. Payouts are reinvested and recurring fees taken off (Form N-PORT Item B.5(a), which points to Form N-1A Item 26(b)(1)) | Yes |
| When did it become public? | The report for a quarter's last month is public "upon filing" (Form N-PORT, General Instruction F, version effective December 2023) | For that version. Earlier versions are not checked |
| How are errors corrected? | A fund may amend at any time and must then answer every item again (General Instruction A) | Yes. Use the first filing and list each amendment |
| May we keep and process it? | The SEC says information on its site "may be copied or further distributed by users of the web site without the SEC's permission" (its privacy page, "Website Dissemination") | For the SEC. Whether a fund or index owner keeps any right in a filed figure is not checked |

Using a fund's return as "what an investor in that fund earned" would be a different question. It would need its own plan and agreement.

## The plan as first written, now withdrawn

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
