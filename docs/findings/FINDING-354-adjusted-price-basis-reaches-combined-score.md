# FINDING-354: Adjusted historical price basis reaches combined score

- **Status:** Historical constructed production-path limitation; later policies in ADR-428/429
- **Date:** 2026-12-06, Codex W49 session2
- **Related:** ADR-004/022/029/124/418/421/423; FINDING-052/322/352/353

Recovered for publication on 2026-12-07. This is historical execution at
`152752000`, before ADR-428/429. Those later decisions adopted dividend-unadjusted
and per-filing split-basis sweep pricing. Present-tense path descriptions below
refer to the executed version only. This package preserves prior behavior; it
does not measure the corrected implementation or certify its basis/PIT claims.
Do not replay the old runner against changed production code.

## Question and fixed comparison

The retained scorecard has no ADR018 survivor and no mature paper configuration;
session1's checked snapshot has 3,329 experiments, 8,889,221 represented lifetime
trials and 44 retained paper configurations. Its median paired configuration
return is −1.80817747 percentage points, with unequal horizons and lifecycle
stopping; it is not account alpha. These existing receipts were consulted, not
recomputed. The principal research obstacle remains sufficient integrated causal
combined-score, security and price/share history for unchanged evaluation floors.

Independent review of an original-filing reconstruction route identified the
price/financial basis join as a concrete unresolved prerequisite. SEC original
filings can support exact contexts; conservative dissemination lags can support
qualified historical research without pretending to know exact first-public
timestamps. Current ticker metadata alone does not establish dated security-class
identity. That route remains unadopted; it is not permission to replace expired422.
The retained route review names the other required integration and source roles.

Before execution, freeze ONE synthetic contrast and obtain independent research
and data reviews. Hypothesis: retrospective price adjustment reaches historical
P/E and P/S percentiles and the actual combined score even when financial rows,
raw quote fixtures and latest price are unchanged. Acceptance requires the exact
precomputed multiple/percentile oracle, unchanged financial rows, complete quality
result, latest price and DCF fields, and a changed value/combined record.

Three synthetic annual rows, 2021–23, have EPS10, diluted shares10, revenue100 and
identical other fixed financials. Raw OHLC fixtures are100 at each fiscal date.
Control adjusted closes are100/100/100; the sole contrast is80/90/100. These are
stipulated illustrative adjustment factors, not an observed issuer, vendor event
series or cash-distribution ledger. A distribution-only interpretation isolates
the valuation basis issue; no split or real-company semantics are certified.

## Actual production-path result

Injected in-memory RawBars pass through the real YFinanceAdapter and normalizer,
sweep `_join_prices`, valuation and `compute_fundamental_record`. No network or
hand-patched annual prices are used. The sweep projects canonical adjusted closes
to `(date, float(close))`, losing their adjustment basis before the fiscal join.
EPS, shares and revenue retain their supplied values.

| Evidence | Control | Adjustment contrast |
|---|---:|---:|
| Historical P/E and P/S | 10 / 10 / 10 | 8 / 9 / 10 |
| Current P/E and P/S | 10 | 10 |
| Both strict-below percentiles | 0 | 2/3 |
| Quality score | 0.5333333333333333 | 0.5333333333333333 |
| Value score | 0.6666666666666666 | 0.22222222222222224 |
| Combined score | 0.3555555555555555 | 0.11851851851851852 |

All frozen acceptance assertions pass. Financial rows other than joined price,
complete quality output, latest price100, intrinsic value, margin of safety,
growth and DCF assumptions agree. No alternate fixture was tried. Complete
inputs, outputs, code hashes and pre-run reviews are in `docs/evidence/FINDING-354`.

The normalizer correctly implements its adjusted-price return-series contract.
The demonstrated limitation is composing that contract with unchanged per-share
valuation denominators. FINDING052 repaired absent historical joins; F322 already
qualified split consistency. The new evidence is this executable linkage into
combined_score, not a newly discovered general concern or measured real incidence.

## Interpretation and next experiment

No actual company score, universe ranking, graduate or paper return is shown
incorrect. Yahoo Close is not established here as an original pre-split nominal
quote, and EPS/shares can themselves be split-restated. Dividing by adj_factor is
not a reviewed universal correction. Preserve canonical return prices, default
scoring, generated records and all historical results. A correction needs an ADR,
tests first and independently reviewed valuation-price and EPS/share basis rules.

Selection accounting: one predetermined synthetic method contrast, zero new
market/configuration trials or source captures. All prior technical/quality-value
selection and ADR414–418 attempts remain counted; no effective-N reset. All
inputs are constructed and known: there is no untouched return geometry or OOS
economic claim. Funded costs, exposure, turnover, drawdown, benchmark excess and
PBO/DSR/WF/holdout/graduation are NOT MEASURED. Resources cost $0.

**The alpha case did not improve.** Input evaluation improved: a separately
reviewed historical panel must retain a valuation quote basis matched to original
financial denominators, separately from its total-return accounting series. Next
input work must name actual free dated security/price/share sources and freeze
one integrated original-fact-to-combined-score panel policy before acquisition;
another parser, issuer witness or standalone numeric guard does not close it.

The next already registered economic experiment remains original ADR418, only
February11,2027 UTC: 83/412, 64 closes/63 intervals, fixed units, 10bp each side,
EW/SPY/cash controls and exact strict positive net excess against all three.
Its full gates stay NOT MEASURED even on screenPASS. No interim study prices,
new root, old-cohort replay, replacement or threshold change occurred.
