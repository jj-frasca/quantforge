# Finding 570 — A final-month exit is invisible in the return history

[ADR-507](../adr/ADR-507-forward-test-of-company-estimates.md) gives a
company its final return in the month it stops trading. Its proceeds then
earn the index return. A company still trading also has a return in that
month. At the end of December 2027, both records can therefore contain
exactly the same twelve numbers.

The [command](../../backend/scripts/forecast_record.py) saved the checksum
of the complete exit file. It compared only the earlier **returns** when
the next year arrived. A whole-file comparison would also reject genuine
new exits. The ambiguity matters because a later change can put index
proceeds back into a stock, change which companies enter monthly ranks
and alter the set compared with the final bear and bull cases.

## Reproduction and correction

Before the fix, all three synthetic command tests accepted a second look
with unchanged first-year returns and a changed December 2027 exit record.
They removed C148, added C148 to an empty history, or replaced C148 with
C147. The last change even preserves the count. Each fixture supplies
subsequent stock returns only through the exit it claims.

Each receipt now also binds the sorted symbol and calendar month pairs
through that look, including the final month and any excluded share class.
The command checks every earlier receipt before scoring. Missing proof
stops the command. The original file checksums remain available for audit.

The [regression test](../../backend/tests/unit/test_forecast_record.py)
also moves the exit into January 2028, removes the earlier proof and
changes a December 2028 exit at the third look. Each conflict stops
without a new receipt. Reordering rows and adding later exits succeeds.

This was a pre-look correction using invented records. It cannot verify
a final payment or establish that any real exit was misreported. No
strategy trial or actual look was run. The frozen forecasts, initial
10 basis point cost, S&P 500 total return comparison, three review dates
and decision limits are unchanged. The next input is still a verified
31 December 2026 close in the share units of each estimate.

## Preparing the next exit file

Carry forward every earlier row, including exits in the previous
December. Append newly documented exits with their last return month.
If the command reports changed or unverified exits, reconcile the local
prior file with its saved checksum and the underlying filings. Preserve
the earlier receipt and stop the look while the discrepancy is unresolved.
