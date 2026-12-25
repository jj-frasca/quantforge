# Fixed synthetic comparison before execution

This is production conformance, not a new economic experiment or source adoption.
Parent/head and hypothesis/acceptance are fixed in pre-review.md. Existing F381/
F382 scorecard and ordinary receipts are reused; no actual score payload is read.

Six fixtures (UTC late launch; parent on-time; last offered completed label in NY):

| Fixture | Late | Control | Completed date |
|---|---|---|---|
| winter | 2026-12-11 16:00 | 2026-12-11 01:30 | 2026-12-10 |
| summer | 2026-06-11 15:00 | 2026-06-11 01:30 | 2026-06-10 |
| spring DST | 2026-03-08 15:00 | 2026-03-08 01:30 | 2026-03-06 |
| autumn DST | 2026-11-01 15:00 | 2026-11-01 01:30 | 2026-10-30 |
| Saturday | 2026-12-12 16:00 | 2026-12-12 01:30 | 2026-12-11 |
| early close afternoon | 2026-11-27 19:00 | 2026-11-27 01:30 | 2026-11-25 |

Each has 60 invented weekday labels ending at the completed date, explicitly
not a certified market calendar. Values are deterministic 100*1.001**i *
(1+0.01*sin(i)); OHLC bounds +/-1%, volume1000. Append one very different valid
current-date partial bar. Freeze at label45 (14 forward bars/grace) or label20
(39 forward bars/default mature lifecycle). These are two fixed boundary cases,
not outcome-selected strategies or parameter trials. Use shipped SMA fast2/slow5.
Both invented symbols start with a real score computed on the first58 labels;
QAONE acquires the completed history; QATWO raises an injected OSError and must
persist exactly unchanged. No graduates/promotions or pool contents.

For each of the12 geometry/freeze pairs run Alpaca with all rows overdelivered
(repository half-open filter), yfinance with injected downloader honoring the
range (fake-imposed filtering), and yfinance overdelivery as a negative control
(repository dataset quality must refuse, preserving both original rows).
Parent late skip is an explicit red control: it cannot satisfy score advancement.
Candidate on-time equivalence is checked against the parent on-time control.
No source retry or altered fixture/threshold on an unexpected result; classify it.

Keep exact score/curve fields and status/reasons equal; closure timestamps follow
the actual launch and may differ. Frozen identity/deflation fields never change.
Acquisition end/code/quality report identities are compared separately, never
removed from stored rows. Observe actual BacktestEngine default0.001 per absolute
signal turnover; gross same-name hold control. No account entry/exit/switching,
borrow, financing, live finality or execution claim. Real economic trial count0.
Network deny guards surround execution; stores live only in TemporaryDirectory.
