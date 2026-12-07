# W49 session2 — fixed offline production valuation evaluation

Status: PRE-RUN; independent research/data reviews required before execution.
Question: does the actual fundamental-sweep price path use retrospective adjusted
prices as if they were contemporaneous historical valuation quotes, changing the
value/combined score while financial facts and raw quotes remain fixed?
Hypothesis: original canonical adjustment flows through _join_prices into
historical P/E and P/S percentiles and into combined_score. This is a known-code,
constructed method comparison, not blind OOS, actual vendor incidence or alpha.

One predeclared contrast, no parameter search or post-result fixture change.
Synthetic symbol QFSYN/CIK1. Three annual years2021/22/23, period_end Dec31,
raw OHLC all100 each, volume1000, EPS10, dilutedshares10, revenue100 each.
Other annual fields constant: net_income10, assets200,currentassets80,
currentliabilities40,longtermdebt50,grossprofit40,OCF15,retainedearnings30,
equity120,FCF10. Full history synthetic source, placeholder nonfiling accession.
Control AdjClose100/100/100; contrast80/90/100. These are stipulated adjustment
factors0.8/0.9/1, NOT a vendor-corporate-action model or actual distribution path.
Adapter downloader is injected in memory; invoke actual YFinanceAdapter,
OHLCVNormalizer, sweep._join_prices, score_valuation, compute_fundamental_record.
As-of2024-01-02UTC; NO network, CompanyFacts parser, issuer or generated data.
Retain complete inputs and both full outputs with source/code hashes.

Before execution expected P/E and P/S historical rawquote oracle10/10/10,
controlpercentile0; adjusted8/9/10,current10 => exact percentile2/3.
Acceptance: exact multiple oracles, unchanged financial fields/quality/latestprice/
DCF/margin-of-safety, changed value_score and combined_score under actual path.
Failure/refusal is reported unchanged; no fixture retries or threshold weakening.
No financial policy fix adopted: splitting versus distribution adjustment and
EPS/shares/class basis require separately reviewed integrated input design.
No 'divide by adj_factor' runtime patch authorized by this evaluation.

One deterministic synthetic comparison, zero new market/configuration/source
trials. Prior trials remain counted, no effectiveN reset. No training/test/untouched
return window: all observations constructed and known. No portfolio economics,
fundedreturn, cost/exposure/turnover/drawdown/benchmark or gate measured.
Resources$0. Original418 and every frozen cohort/root remain untouched.
The result can establish a concrete input-methodology limitation, never alpha.
