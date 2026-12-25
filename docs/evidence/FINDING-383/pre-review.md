# Independent pre-outcome scope review — W51 session 4

Reviewer: research-expert subagent, separate from the implementer. APPROVE one
bounded offline comparison of PR128 head
`ac451e2a4f11d4747fea2b641dd7620b796e7bde` against its parent
`828637eeb3b951e092d2b0e8fc22e8d77173f24c`. No merge/release recommendation.

The PR already tests cutoff arithmetic and main through an injected Alpaca
adapter with management mocked. Repeating that alone duplicates completed work.
The useful gap is actual dataset → managed scoring/lifecycle → isolated persistence.

Hypothesis: midnight truncation prevents an offered current-date partial bar
from reaching managed scoring, preserving the completed-session economic evidence
of an earlier admitted launch. Compare candidate late and parent on-time with
identical invented bars, frozen positions, strategies, costs and completed history.
Use two invented open symbols, one fresh completion and one failed-source
carry-forward. Compare every row, not only book hashes.

Fix winter/summer weekday, spring/autumn DST transition, Saturday and early-close
afternoon fixtures before running. Before16:15 the end is New York midnight with
its actual date's offset. Early-close afternoon intentionally keeps the previous
session; that does not establish latest-session coverage.

Acceptance: no current-day partial bar in candidate datasets; completed labels,
net economic scores and curves match paired on-time controls; frozen identity
unchanged. Request end/check time/code metadata may differ and must be reported.
Failed sources stay explicit carry-forwards. Isolate clocks/provider/persistence.
Use both adapters only with injected transports; distinguish fake yfinance range
filtering from repository-enforced filtering. Classify discrepancies by boundary
and stop; do not broaden into order-state implementation or provider finality.

Existing internal turnover costs stay. Zero new economic strategy trials,
untouched return windows, real accounts/orders/fills or alpha results. Synthetic
cases do not increase economic trial denominators. Passing supports production
semantics only, not ordinary recovery, finality, current quotes or safe automatic
orders. Dot's pending decision and QF-PAPER-ORDER-STATE-01 remain separate.
