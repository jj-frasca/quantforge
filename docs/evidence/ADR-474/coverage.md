# ADR-474 coverage: month-end prices for every S&P 500 member, 2011-06 to 2026-06

- **Date:** 2026-12-17 (session #414; counts updated in #415 after adding two trusts)
- **Scope:** price extraction only. No return on a portfolio, score or ranking was computed, and no
  fundamental was read.
- **Universe:** the 805 share classes of the ADR-455 snapshots (keys from ADR-467). Each class is needed
  at the 13 month-ends from the June snapshot that names it through the following June.

## Result

| Class-months | Count | Share |
|---|---|---|
| Admitted: two fund families agree | 89,874 | 98.4 % |
| One family only | 459 | 0.5 % |
| Conflict | 28 | under 0.1 % |
| No price, before the class's last mark | 48 | 0.1 % |
| No price, after the class's last mark | 924 | 1.0 % |
| **Total** | **91,333** | |

The months are counted over the fixed interval 2011-06 to 2026-06, whether or not a filing was found for
them. Every one of the 181 months has filings.

**June to June.** A portfolio formed in June from a snapshot needs a price for each member at both ends of
the year. Of 7,544 memberships in the 2011 to 2025 snapshots:

| Admitted price | Memberships |
|---|---|
| At both ends | 7,400 (98.1 %) |
| At the start only | 139 |
| At the end only | 2 |
| At neither | 3 |

Before T. Rowe Price and CREF were added, 311 memberships had a start price only. When a member leaves
the index the S&P 500 funds sell it, and Vanguard was then the only family that reported it in June.
Both added trusts hold total-market portfolios and report at quarter-ends. Campbell's 2026-06 was kept as
a holdout while they were added: three families now give 22.27, the figure the reviewer had found
independently. Most of the 139 left are members that were acquired or delisted during the year. `coverage.json` lists the last month observed and the last month
admitted for each class separately. Neither says that the class stopped trading.

Warner Bros. Discovery had no mark for 2022-04 to 2022-06 until session 416: an alias kept the
cancelled Discovery Series C under the same printed name, so funds' bare-name rows fitted two classes and
were not used. Removing it admitted those three months (eight families report them). A test now refuses
a bare name that shares its months with another class.

Every class is seen at least once. The last group contains the members that were acquired or delisted
during the year. Whether
a class really stopped trading then still needs the evidence ADR-460 asks for.

The classes with the most months not admitted are second share classes, whose printed names often omit
the class: Discovery A and C, Fox B, 21st Century Fox B, Under Armour C and Alphabet C.

## Accuracy for surviving members

Admitted marks were compared with yfinance closes, with later splits undone, for classes in the 2026
snapshot that yfinance still serves.

| Measure | Value |
|---|---|
| Comparisons | 67,175 over 181 month-ends |
| Tickers where yfinance's series differs by a constant factor | 6 (APH, SPGI, MNST, CTVA, HWM, CRWD) |
| Comparisons without those six | 66,430, at least 273 in every month |
| 99th percentile of the absolute difference | 0.001 % |
| 99.9th percentile | 0.12 % |
| Differences above 0.5 % | 2 |

- For five of the six, the factor equals a split or spin-off adjustment that yfinance lists after the
  comparison data ended on 2026-06-30. For HWM the factor is constant at 1.304 until 2020-03, when it
  separated from Arconic. yfinance lists no event for it, so that cause is inferred.
- SNDK in 2026-06 is one of the two: yfinance lists an 8-for-1 split on 2026-11-20.
- CCI in 2020-07 is the other. yfinance shows the same close, 170.21, on July 30 and July 31. Three fund
  families report 166.70 for July 31. The yfinance value looks repeated, but no third source was checked.

Because the comparison covers every month-end, it would show a month whose prices were taken from
another date. It found none.

**Limit.** This covers members that still trade. Departed members had no second source until
[FINDING-570](../../findings/FINDING-570-departed-prices-confirmed.md) compared 13,010 of their marks. Their marks
come from the same documents, and rule 8 ties them to the neighbouring rows that were checked.

## Follow-up audit of departed members (2026-12-17)

This audit was run before the second revision of ADR-474. That revision moved no admitted price by more
than 0.004 % and added 672 marks, which the audit does not cover.

Reviewer QF-ADR474-PRICE-QA-01 showed two synthetic cases that the admission rules let through: two
identical stale documents when nothing current disagrees, and two families sharing one wrong-unit row
among correct neighbours. The rules still allow both. The published panel was therefore checked for them
with evidence the rules do not use.

| Check | Result |
|---|---|
| Admitted marks of classes outside the 2026 snapshot that could be tied back to their rows | 21,119 |
| Two or more families whose surrounding rows match yfinance closes of surviving members | 20,663 (97.8 %) |
| One such family | 370 |
| No such family | 86 |
| Marks more than 4x from both adjacent marks in the same direction | 0 |
| Steps of more than 8x between consecutive marks of any class | 13: twelve in classes that split, and First Republic in 2023-03 |

A surrounding block counts when at least 5 of the 50 rows around the mark have a yfinance close and 80 %
of those match it. This rules out a stale or wrong-unit schedule for the 20,663 marks. It does not prove
a row's own identity, and a smaller error shared by two families in one row would not show. The 456
other marks rest on the admission rules alone.

Printed dates were also read: the nearest date above each row that stands in a schedule heading. They
disagree with the report date for about 1 % of rows. Those in the list that were looked at are mostly
comparative tables, headings such as "since 2011-11-01", and SSGA's embedded master-fund schedules. The
printed date is too often absent or ambiguous to be an admission rule, so it stays an audit.

The denominator of all coverage figures is snapshot classes times months. A gap after a class's last
mark is not a terminal event, and the 66,430 comparisons cover surviving members only.

## Large monthly moves

47 moves above +90 % or below -45 % belong to classes outside the comparison. They were read by eye
against known events, not checked against filings. They look like splits (Flowserve, FMC, Cabot),
reverse splits (Tenet, Xerox), separations (ITT, Sallie Mae), and the falls of March 2020 and of First
Republic in 2023. Splits and separations must be handled before any return is computed.

## Files

| File | Content |
|---|---|
| `fetch_filings.py` | Downloads the documents from EDGAR |
| `build_panel.py` | Rebuilds everything below from them |
| `aliases.json` | Printed issuer names per class, with months. Proposed by matching EDGAR and snapshot names, then corrected by hand for renames, reused names and share classes |
| `filings.json.gz` | Name and SHA-256 of the 2,659 documents |
| `marks-*.csv.gz` | The admitted prices, unadjusted, with their rounding bands and fund families |
| `coverage.json` | Counts, last months and gaps per class |

One Fidelity annual report (0000819118-24-000015, 2023-11-30) could not be downloaded: EDGAR
returned an error twice. The 2023-11-30 prices come from other documents.

## Still needed before any return

Dividends, splits and separations, and the value received when a class ended. None is covered here.
