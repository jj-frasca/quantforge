# ADR-429: Express sweep valuation prices in each filing's split basis

- **Status:** Accepted (revised 2026-12-07); implemented. FINDING-357 returned NOT_SUPPORTED under its
  pre-stated criterion (split-level 76.5% < 80%). The pre-registered fresh-sample retry,
  FINDING-358, returned SUPPORTED (92.8% of pairs, 92.3% of issuers restated). Only clean
  splits are applied, per FINDING-358.
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 370 under standing autonomy
- **Evidence:** FINDING-356 (split leg moves real rankings), FINDING-322 (row selection)
- **Related:** ADR-004, ADR-022/023, ADR-124, ADR-428 (dividend leg)

## Context

After ADR-428 the sweep joins yfinance's split-adjusted, dividend-unadjusted `Close`, which is
expressed in today's share basis. The EDGAR per-share figures it divides are not. `_annual_facts`
keeps the latest-filed row per `fy` label. On ties, input order decides, so the kept row can be
a comparative or short-period row of that filing (FINDING-322). That does not change its split
basis: every row in one filing, comparatives included, is in that filing's basis. Under
US GAAP (ASC 260-10-55-12), EPS and share counts in a filing are restated retroactively for
any split that takes effect before the statements are issued. Splits after issuance are not
reflected. So a fiscal year's EPS and diluted shares are in **the split basis as of that row's
filing date**, whichever row was selected. (The period end `t` can still be wrong, per
FINDING-322. That is out of scope here.)

Today's basis is wrong by the product of all split ratios after the filing date. FINDING-356
measured that leg on real small/mid caps: 13 of 148 value scores moved, all down, and the
Spearman of `combined_score` fell to 0.908. A 4:1 split since a year's 10-K makes that year's
historical P/E four times too low, so today looks expensive against the company's own past.
The current multiple has the same flaw if a split followed the latest 10-K.

## Decision

For each fiscal year with a period end `t` and a selected filing date `f`:

    valuation_price(t, f) = split_adjusted_close(t) × Π r_s  for every split s with ex-date > f

`r_s` is yfinance's `Stock Splits` ratio (new/old; 4.0 for 4:1, 0.1 for 1:10). Only
**clean** events count: `r` or `1/r` within 0.5% of `p/q` with integers `q ≤ 4`, `p ≤ 1000`,
and `|r − 1| > 0.1` (FINDING-358's validated definition). A non-clean event (a spin-off
adjustment, a merger ratio, a small stock dividend) is ignored, which is today's behaviour
for it. [UNCERTAIN] Whether yfinance's `Close` is itself scaled by such pseudo-splits was
not measured. If it is, ignoring a non-clean event keeps today's mismatch. Applying a
clean pseudo-split fixes only filings from before the event; EPS filed after it stays
mismatched, because EDGAR never restated it. A split whose ex-date falls within 7 calendar
days (about 5 trading days) after `f` leaves that price None. The current
price uses the same rule with the latest year's `f`. `f` is the `filed` date of the year's
selected EPS row, falling back to the revenue row's. When no split falls after `t`, the factor
is 1 and no `f` is needed. When a split falls after `t` and the year has no `filed` date, the
year's price is left None. Its basis is unknown, and dropping one year beats a wrong percentile.
The year's price is also None when a split's ex-date falls within 7 calendar days after `f`:
practice varies on splits declared before issuance but effective after it (SAB Topic 4C).
In the no-period-end fallback, which fetches only 14 days of prices, no current price is
returned when any clean split falls in that window.

Implementation, all reviewed, tests first:
1. **Pinned files are not touched.** `app/data/sources/yfinance.py` and
   `app/data/normalizers/ohlcv.py` are hash-pinned by the sealed ADR-424/418 evaluator
   (`POLICY_PATHS`). An implementation review caught a first draft that edited them. The
   split events therefore ride **beside** the bars, in a new module.
2. `app/data/sources/yfinance_splits.SplitAwareYFinanceAdapter.fetch_bars_and_splits(symbol,
   start, end)` makes **one** download (`history(auto_adjust=False, actions=True)`) and
   returns `(list[PriceBar], list[(date, float ratio)])`. The bars come from the unchanged
   `OHLCVNormalizer`. It shares retry/`OSError` normalization semantics with `YFinanceAdapter`.
   A non-finite or non-positive split ratio is a `ValueError` (a data verdict), and the
   sweep degrades that record to quality-only. Only the sweep uses this adapter.
3. Pure `attach_filing_basis_prices(history, closes, splits)` in `price_join.py` returns the
   priced history and the current price.
4. The sweep's `_join_prices` uses 2 and 3. `attach_fiscal_year_prices` stays as it is for its
   other callers.

## Known limits (stated, not solved)

- Diluted shares carry no row metadata, so P/S borrows the EPS/revenue filing date. Both come
  from the same `_annual_facts` selection, so they usually share a filing; this is not verified.
- A 10-K/A or late restatement selected as "latest filed" moves `f` later. The rule still holds
  for whatever filing was selected.
- yfinance split history is the only source of split events and is not cross-checked against
  EDGAR's dei/8-K split disclosures.
- The hunt's RECORD-FIRST value path (`value_wiring.py`) is still deferred, as in ADR-428.
- yfinance records some non-split events as clean-ratio "splits". FINDING-358 found about
  2–3 of 65 issuers (VIAV's spin-off at about 7/4, SAFE's merger ratio 0.16, possibly
  ANAB) [ASSUMPTION]. This
  rule mis-scales those histories. Under today's rule, every genuine splitter is mis-scaled.
  EDGAR's split-ratio tag covers 36 of 65 issuers, too few to gate on by itself.
- A 10-K/A selected as "latest filed" may not restate for an intervening split
  (FINDING-358, JRSS).
- ADR-418's sealed cohort, frozen roots and historical records are untouched. A shard that
  fails a sweep keeps its earlier-basis records until a later sweep.
- The motivating numbers (FINDING-356 arm C: splits after `t`, not `f`) are evidence that
  the effect matters, not that this rule is right. FINDING-357 checks the premise on real
  filings first. After implementation, incidence is re-measured under this rule.

## Alternatives considered

1. **Splits after the period end `t` (FINDING-356 arm C).** This mishandles splits between `t`
   and `f`, which GAAP already restates. Rejected in favour of `f`.
2. **Restate EDGAR per-share figures into today's basis.** Same arithmetic, inverted, but it
   would change stored EPS/shares that other consumers (DCF, quality) read. Rejected: adjusting
   the price keeps the change local to valuation.
3. **Leave it.** Rejected: a measured ranking effect that consistently penalises splitters.

## How to reverse

Point `_join_prices` back at `attach_fiscal_year_prices` over the ADR-428 closes, and the sweep
back at `YFinanceAdapter`. Delete `attach_filing_basis_prices`, `is_clean_split`,
`app/data/sources/yfinance_splits.py` and their tests, and restore the five
`monkeypatch.setattr(sweep, "YFinanceAdapter", ...)` test lines.

## Observed after deployment (2026-12-07)

The first sweep on this basis (run 47774531441, commit `72652219b`) had shard record and error
counts identical to the previous sweep's. Both sweeps ran with no US trading session between
them. Against the ADR-428-only pool (`e68e87fad`), 203 issuers with an unchanged fiscal year
had a different `value_score`: 94 rose, 109 fell, and 8 lost their value leg (unknown or
ambiguous basis). The risers include forward splitters such as AVGO, CMG, NOW, CSX and WRB,
whose pre-split own-history multiples had been understated. Most fallers are reverse-split
small caps whose value had been inflated. Top-quintile `combined_score` overlap: 629 of 647
across 3,239 issuers scored in both. This is descriptive confirmation, not an economic result.
