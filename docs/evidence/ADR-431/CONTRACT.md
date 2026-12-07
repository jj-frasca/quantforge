# ADR431 constructed integration contract — fixed before fixture execution

This is offline software capability, NOT original issuer evidence, source coverage,
OOS economics, a new market trial or a prospective alpha experiment. No HTTP or
actual cohort/timing root is authorized. Independent pre-implementation research
and data reviews approved the integrated ADR. Existing frozen cohorts/418/422 stay.

One fixed complete flat-price fixture: five CIKs1..5, symbolsQFA..QFE, benchmarkSPY.
Synthetic business-day calendar2017-01-02 through2025-01-01 inclusive, at21:00UTC;
this deliberately includes real exchange holidays and is NOT called an NYSE calendar.
Evaluate the first504 calendar labels on/after2021-01-04. All six canonical price
series cover the entire calendar, OHLC100,adj_factor1,volume1000,source='yfinance'
only as a synthetic schema label. No vendor or live price claim. Quote basis
vintage2025-01-01, source retrieval2025-01-02. Declared no-change audit spans
2017-01-01 through basis vintage, with one constructed NO_CHANGE event per issuer;
completeness/continuity/audit assertions are stipulated fixtures, not historical proof.

Each issuer has two original XML/XHTML fixture filings with explicit node-ID
bindings, original context/entity/unit bytes and DEI/class roles. Baseline filed
2020-01-10 contains complete2017/2018/2019 calendar-year intervals and closing
balances. Second filed on evaluation-label230 (zero-based) contains2018/2019/2020.
Every raw annual role in both filings, unless explicitly changed below:

| Role | Exact value |
|---|---:|
| revenue | 1000 |
| net_income | 100 |
| eps (diluted) | 10 |
| shares_diluted | 10 |
| total_assets | 2000 |
| total_current_assets | 800 |
| total_current_liabilities | 400 |
| long_term_debt | 500 |
| gross_profit | 400 |
| operating_cash_flow | 150 |
| retained_earnings | 300 |
| total_equity | 1200 |
| capex | 50 |

Only QFE's second filing2020 row changes: net_income150,EPS15,currentassets1000,
longtermdebt400,grossprofit800,CFO200. EPS×shares=NI in both constructed cases.
FCF always comes from actual source CFO−capex. These values are fixed, not searched.
All security covers state Common Stock/NYSE with the exact issuer symbol/CIK.

Required comparisons and oracles:
- Real original-byte verifier and actual existing quality/value scorer produce all
  five504-row score/citation paths; prices are cut off at each preceding session.
- Five complete sessions after filing-date close precede eligibility; same-day
  filing is not eligible. Second filing is available before segment2 selection.
- Initial exact score ties select QFA by CIK; the predeclared improved QFE filing
  should select QFE for segment2. A contrary result is investigated/reported, not
  fixed by changing these numerical fixture values after execution.
- Each252-close segment has251 price intervals and resets cash1. Fixed units,
  no rebalancing or free cross-segment position transfer. Cost c=1/1000 per side.
- Flat gross return0; exact top/EW/SPY net return−2/1001; cash0. Exact top excess
  vsEW/SPY0 and vscash−2/1001; synthetic all-three screenFAIL. Native funded_hold
  results remain companion approximations; no tolerance decides exact signs.
- A later filing-fact perturbation cannot affect any earlier score or account
  selected before its eligibility; later scores may change. Source/mapping/unit/
  context/audit/calendar/basis failures refuse before any economic output.

TDD unit/property tests may use additional predeclared constructed values to test
source transformations, chronology and account arithmetic; they are not market
trials or alternate searched alpha fixtures. Preserve complete source fixture and
full result in portable compressed JSON with deterministic gzip metadata, plus
code hashes and final independent reviews. Real quality-report UUIDs/check times
are retained actual audit metadata; independent replay compares scientific fields
while allowing only those fresh audit identities/timestamps to differ. Do not
claim byte-identical complete result replay. No old filing capture is reused.

Acceptance: complete integrated software capability and retained oracle evidence;
NOT actual source sufficiency or alpha. PBO/DSR/stability/WF/holdout graduation are
NOT MEASURED. Existing research selection/414–418 attempts remain counted; effectiveN
is not reset. Costs/resources$0. Next live integrated qualification still needs a
separate complete roster/calendar/source protocol and exact-harness review.
