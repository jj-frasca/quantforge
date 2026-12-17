# ADR-474 coverage: month-end prices for every S&P 500 member, 2011-06 to 2026-06

- **Date:** 2026-12-17 (session #414)
- **Scope:** price extraction only. No return on a portfolio, score or ranking was computed, and no
  fundamental was read.
- **Universe:** the 805 share classes of the ADR-455 snapshots (keys from ADR-467). Each class is needed
  at the 13 month-ends from the June snapshot that names it through the following June.

## Result

| Class-months | Count | Share |
|---|---|---|
| Admitted: two fund families agree | 89,199 | 97.7 % |
| One family only | 749 | 0.8 % |
| Conflict | 40 | under 0.1 % |
| No price, before the class's last mark | 251 | 0.3 % |
| No price, after the class's last mark | 1,094 | 1.2 % |
| **Total** | **91,333** | |

Every class is seen at least once. The last group contains the members that were acquired or delisted
during the year. `coverage.json` lists the last month seen for each class whose marks end early. Whether
a class really stopped trading then still needs the evidence ADR-460 asks for.

The classes with the most months not admitted are second share classes, whose printed names often omit
the class: Discovery A and C, Fox B, 21st Century Fox B, Under Armour C and Alphabet C.

## Accuracy for surviving members

Admitted marks were compared with yfinance closes, with later splits undone, for classes in the 2026
snapshot that yfinance still serves.

| Measure | Value |
|---|---|
| Comparisons | 67,072 over 181 month-ends |
| Tickers where yfinance's series differs by a constant factor | 6 (APH, SPGI, MNST, CTVA, HWM, CRWD) |
| Comparisons without those six | 66,338, at least 273 in every month |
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

**Limit.** This covers members that still trade. Departed members have no second source. Their marks
come from the same documents, and rule 8 ties them to the neighbouring rows that were checked.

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
| `filings.json.gz` | Name and SHA-256 of the 2,081 documents |
| `marks-*.csv.gz` | The admitted prices, unadjusted, with their rounding bands and fund families |
| `coverage.json` | Counts, last months and gaps per class |

One Fidelity annual report (0000819118-24-000015, 2023-11-30) could not be downloaded: EDGAR
returned an error twice. The 2023-11-30 prices come from other documents.

## Still needed before any return

Dividends, splits and separations, and the value received when a class ended. None is covered here.
