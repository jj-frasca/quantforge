# Rule, written 2026-12-30 before any quarterly order figure was read (FINDING-613)

Question: do First American's newly opened commercial orders say where its commercial revenue goes next?

- Source: the quarterly results releases of First American Financial (SEC, CIK 1472787, form 8-K item 2.02), all quarters it gives since 2010. Each figure from the release for its own quarter.
- Origin: a quarter t. Signal: change in commercial orders opened per year-ago quarter.
- Target: change in commercial revenue against the year-ago quarter, two quarters later (main) and one quarter later (shown).
- Forecasts: (A) the latest change in commercial revenue goes on. (B) revenue changes as much as opened orders did. (C) no change.
- Score: average size of the error over all origins. B is useful if its error is at least 10 % smaller than A's and smaller than C's, two quarters ahead, both on all quarters and without targets in 2020 and 2021.
- If B is useful, October's -14 % and November's -12 % (third quarter: +2 %) are read as a forecast for the second quarter of 2027. If not, the page may not use orders to foretell revenue.
- Known before: the page's yearly commercial revenue for 2019, 2023, 2024, 2025, and this autumn's order changes. I expect B to win.
- One run. No other lag, smoothing or cut-off.
