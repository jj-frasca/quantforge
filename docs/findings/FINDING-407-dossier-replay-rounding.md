# FINDING-407 — Dossier replay across platforms

[CI 51407697391](https://github.com/jj-frasca/quantforge/actions/runs/51407697391)
failed the exact dossier replay at 0a0e63c88. In NerdWallet's traffic
sensitivity, case `margin_slips_lower_multiple`, the saved annual return
was −0.08411385262634063 and Linux computed −0.08411385262634075.
Both values use $6.215455950540957 at exit and $8.09 at entry. Subtracting
the assumed 8% index return carried the discrepancy into excess return.
The earlier local full gate preceded the arrival of this dossier.

The two gross growth factors are adjacent binary64 values. Library power
functions can round to opposite sides of the same root. Subtracting one
makes their difference look larger in units of the much smaller net return.
Testing net returns with a general relative tolerance would admit unrelated
errors and behave poorly near zero.

The replay now checks both saved and computed annual returns independently.
Use the exact binary64 inputs to the power operation, including the rounded
exponent 1 / years, and compute a decimal reference at 80 digits. Accept
only the two bracketing gross values after binary64 subtraction of one,
or the single result for an exact reference. This is a numerical check on
these dossier inputs, without a universal correct-rounding claim. Each
excess must exactly equal its own annual return less the index assumption.
All other fields and case keys still compare exactly.

Tests cover both observed returns, neighbors outside the bracket, an exact
unit factor and an inconsistent excess. No production arithmetic, financial
threshold, saved valuation, research verdict or trial count changes.
