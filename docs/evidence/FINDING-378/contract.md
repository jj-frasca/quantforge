# FINDING-378 contract — the cross-sectional gate's beat-buy-and-hold condition, as implemented

Frozen before any of the measured statistics below were computed. Session #379 (autonomous).
Pre-run review (research-expert): APPROVE WITH CHANGES — 2 required (narrow the no-long-only
claim; firm-weighted buy-and-hold) and optional 1–4 applied. Before freezing, the downloaded CSVs
were opened only to list their section titles (no values read) to confirm the parser's selectors
are unique; parsing now starts at 1963-07 so pre-span missing markers cannot abort the run.

## Why

FINDING-377 mapped the gate onto a **long-only** quality tilt: `holdout_sharpe > 0` tested at the
long-only Sharpe, `beats_buy_and_hold` tested as the top-minus-universe spread. The unmodified
cross-sectional gate does not do that. In code:

- `run_cross_sectional_search` → `_score_holdout` (`backend/app/research/cross_sectional/search.py`)
  scores `portfolio_returns(...)`, whose weights are `panel.long_short_weights`: **dollar-neutral**,
  +1 shared by the top quantile, −1 by the bottom quantile, equal shares within each leg.
- Its `buy_and_hold_sharpe` is `sharpe_ratio(asset_returns(prices).mean(axis=1))`: the
  **equal-weight long-only universe**, rf = 0.
- `GraduationGate` then requires `holdout.sharpe > holdout.buy_and_hold_sharpe`.

So the condition a quality rule must meet "through the unmodified gate" is
**SR(top quintile − bottom quintile, dollar-neutral) > SR(equal-weight long-only universe)**.
`forward.py` `score_forward` (ADR-025) uses the same dollar-neutral semantics against the same
benchmark. There is **no long-only path through `run_cross_sectional_search` → `GraduationGate`**
or through `score_forward`. Long-only top-quintile *evaluators* do exist —
`published_portfolio.py` (ADR-417) and `prospective_portfolio.py` (ADR-418/424; top quintile vs
equal-weight eligible universe vs SPY) — and they match FINDING-377's mapping, but they neither
search nor graduate. The ADR-418 files are hash-pinned (`POLICY_PATHS`): a step-2 ADR wanting
long-only semantics would wrap them in new modules, never edit them. This contract measures that
condition on the same published data family FINDING-374/377 used. It adds no trial, reads no pool,
touches no cohort, writes nothing to `data/`.

The author has read FINDING-377's long-only and top-minus-universe numbers. This measurement does
not select a hypothesis; it states what the existing gate computes. It is not step 2 of FINDING-376.

## Data

Ken French `25_Portfolios_ME_OP_5x5_CSV.zip` and `25_Portfolios_5x5_CSV.zip` (ME × BE/ME), monthly,
downloaded into `/tmp/qf379/kf/` (own directory, runner kept outside it). sha256 and vintage line
recorded in the result. The BIG size row (cells 21–25, low to high sort variable).

## Engine analogs (pre-stated)

- **Long-short** `LS = BIG Hi − BIG Lo` (quintile 5 minus quintile 1 of the large-cap row).
- **Buy-and-hold** `BH` = firm-count-weighted average of the 5 BIG cells, using the CSV's
  "Number of Firms in Portfolios" section (VW: weight by count × "Average Market Cap"). French's
  5×5 sorts are independent with NYSE breakpoints, so the BIG cells hold very unequal firm counts;
  a plain cell mean overweights thin cells. The cell-mean version is reported as secondary.
- Sharpe annualized `mean/sd·√12`, rf = 0 on both, like `metrics.sharpe_ratio`.
- **Primary:** OP sort, **EW** section (the engine equal-weights within legs and in the benchmark),
  POST2000 span (2000-01 onward). Secondary: VW section, BM sort, FULL (1963-07+) and RECENT
  (2010-01+) spans — all reported, none promoted.
- Holdout length **71 months** (≈5.9 y, taken from FINDING-377's figure for today's holdout, not
  recomputed from the current split).

## Statistics

All probabilities are **plug-in**: the span's SR and ρ are treated as true; their own estimation
error is ignored. `monthly_sr_diff` and its SE are reported raw so the class can be re-derived at
any other holdout length.

- `p_beats_buy_and_hold` = P(SR̂(LS) > SR̂(BH)) over 71 months, normal approximation with the
  Jobson–Korkie/Memmel (2003) variance, plugging in the span's monthly Sharpes and correlation.
- `p_holdout_positive` = P(SR̂(LS) > 0), Lo (2002) iid SE.
- `window_pass_fraction` = share of overlapping contiguous 71-month windows with SR(LS) > SR(BH).
  Descriptive only (windows overlap, not independent). `window_joint_pass_fraction` also
  requires SR(LS) > 0, since the gate needs both conditions.
- Also reported for reference: SR of the long-only top cell and of top-minus-universe (FINDING-377's
  quantities), so the two mappings sit side by side.

## Pre-stated classes (on the primary `p_beats_buy_and_hold`)

- `NOT_BINDING` ≥ 0.80; `BINDING` in [0.50, 0.80); `BINDING_HARD` < 0.50.

Whatever the class, the finding states: FINDING-377's 95.5% / 76.1% pass probabilities describe a
long-only gate this project does not have. A step-2 pre-registration must either run under the
dollar-neutral semantics measured here, or first add a long-only path by its own ADR (a new
portfolio construction, not a threshold change — and it must not be chosen because of this result).

## Not measured / caveats (pre-stated)

- Gross of costs. A dollar-neutral book turns over both legs; costs are larger than long-only.
- BIG Hi − BIG Lo is not a within-universe quintile: OP/BM breakpoints are NYSE-wide, unlike
  `long_short_weights`, which ranks within the supplied universe.
- French cells are NYSE-breakpoint size-sorted, annual June rebalance; the engine re-ranks every
  bar on the supplied signal. Static ADR-029 snapshots are not PIT (search.py flags this itself).
- Short-leg borrow costs, short availability and the BIG Lo-OP cell's composition are unmodelled.
- Normal approximation; monthly not daily.

## Run

Once, from `backend/`: `uv run python ../docs/evidence/FINDING-378/runner.py
/tmp/qf379/kf/25_Portfolios_ME_OP_5x5_CSV.zip /tmp/qf379/kf/25_Portfolios_5x5_CSV.zip`.
The runner opens `result.json` exclusively; a rerun fails rather than overwriting.
