import { z } from 'zod'

// Response contract OWNED BY THE BACKEND (WP-D, backend/app/api/v1/lab.py). These mirror the
// pydantic models LeaderboardRow (research/lab/universe.py) and PaperPosition + ForwardScore
// (research/lab/paper.py). We parse at the network boundary (frontend-typescript rule) but keep
// the schemas minimal — the backend is the single authority on shape
// (feedback-frontend-shadow-validators), so we validate only the fields the dashboard reads and
// do NOT re-encode backend invariants (e.g. no bounds on Sharpe). `status` is the one closed set
// we guard, because the UI branches on it.

export const leaderboardRowSchema = z.object({
  symbol: z.string(),
  strategy_name: z.string(),
  deflated_sharpe: z.number(),
  graduated: z.boolean(),
  // ADR-018: null for non-graduates (no holdout score / deflation verdict).
  holdout_sharpe: z.number().nullable().optional(),
  survives_universe_deflation: z.boolean().nullable().optional(),
})

export type LeaderboardRow = z.infer<typeof leaderboardRowSchema>

export const leaderboardSchema = z.array(leaderboardRowSchema)

// ADR-023 forward equity point: a normalized index (base 1.0) compounding each post-freeze bar.
export const forwardEquityPointSchema = z.object({
  timestamp: z.string(),
  strategy_equity: z.number(),
  buy_and_hold_equity: z.number(),
})

export type ForwardEquityPoint = z.infer<typeof forwardEquityPointSchema>

// ADR-019 forward score: scalar metrics + the ADR-023 per-bar `forward_equity` series (defaulted
// so scores persisted before ADR-023 still parse). `beats_buy_and_hold` is the honest bar.
export const forwardScoreSchema = z.object({
  forward_bars: z.number().int().nonnegative(),
  forward_return: z.number(),
  forward_sharpe: z.number(),
  buy_and_hold_return: z.number(),
  buy_and_hold_sharpe: z.number(),
  beats_buy_and_hold: z.boolean(),
  as_of: z.string(),
  forward_equity: z.array(forwardEquityPointSchema).default([]),
  // ADR-361/362: counts forward turnover, not exposure. Zero can coexist with measured returns.
  // Defaulted for pre-ADR-073 scores; a default zero does not attest historical execution.
  forward_trades: z.number().int().nonnegative().default(0),
})

export type ForwardScore = z.infer<typeof forwardScoreSchema>

// Graduates view (backend/app/api/v1/graduates.py): the research-pool experiments that cleared the
// gate, best-first. A projection of the leaderboard restricted to graduates (no `graduated` field —
// every row is, by construction). We validate only what the panel reads.
// ADR-403: recorded evidence only; financial constraints belong to the producer.
const recordedDcfSettingsSchema = z.strictObject({
  discount_rate: z.number().finite(),
  terminal_growth: z.number().finite(),
  min_growth: z.number().finite(),
  max_growth: z.number().finite(),
  projection_years: z.string().regex(/^(?:0|-?[1-9][0-9]*)$/),
})

export const graduateRowSchema = z.object({
  symbol: z.string(),
  strategy_name: z.string(),
  deflated_sharpe: z.number(),
  holdout_sharpe: z.number().nullable().optional(),
  survives_universe_deflation: z.boolean().nullable().optional(),
  // ADR-023: null when value was off or the name is unscorable (e.g. an ETF with no 10-K).
  undervaluation_score: z.number().nullable().optional(),
  dcf_assumptions: recordedDcfSettingsSchema.nullable().optional(),
})

export type GraduateRow = z.infer<typeof graduateRowSchema>

export const graduatesSchema = z.array(graduateRowSchema)

// Cross-sectional view (backend/app/api/v1/cross_sectional.py, ADR-024): the latest cross-sectional
// hunt — its per-strategy finalists, graduation verdict, and universe size. `null` when no hunt has
// produced a record yet (an empty/missing pool is a normal answer, not an error).
// `ic_*` (ADR-035) is the per-date rank correlation between the signal and next-period returns —
// whether the RANKING carried information, which the Sharpe columns cannot distinguish from a
// couple of names carrying the P&L. Optional: trials recorded before ADR-035 were never measured.
// ADR-328: the browser accepts parsed safe integer counts, then uses exact BigInt
// intermediates for compact geometry. Python counts beyond this range fail at the boundary.
const purgedDiagnosticSchema = z.object({
  method: z.enum([
    'restricted-shift-family-purged-equal-weight-continuation-v1',
    'restricted-pandas-3.0.6-cython-high-purged-equal-weight-continuation-v2',
    'restricted-pandas-3.0.6-cython-alpha9-purged-equal-weight-continuation-v3',
    'restricted-pandas-3.0.6-numpy-2.5.4-cython-alpha4-purged-equal-weight-continuation-v4',
    'restricted-pandas-3.0.6-numpy-2.5.4-cython-decay-reversal-purged-equal-weight-continuation-v5',
  ]),
  status: z.enum(['measured', 'unsupported', 'no_usable_folds']),
  n_bars: z.int().positive(),
  requested_folds: z.int().min(2),
  floor: z.int().nonnegative(),
  reason: z.enum([
    'unsupported_factory', 'unsupported_parameters', 'unsupported_price_dtype',
    'unsupported_pandas_version', 'unsupported_numpy_version', 'unsupported_rolling_engine',
  ]).nullable().optional(),
  dependency_rule: z.enum(['shifted-momentum-v1', 'shifted-reversal-v1', 'rolling-high-v1', 'rolling-alpha9-v1', 'rolling-alpha4-percentile-v1', 'rolling-decay-reversal-v1']).nullable().optional(),
  max_price_lag: z.int().positive().nullable().optional(),
  embargo: z.int().nonnegative().nullable().optional(),
  kept_fold_ordinals: z.array(z.int().nonnegative()).nullable().optional(),
  mean_oos_sharpe: z.number().finite().nullable().optional(),
  mean_oos_hold_sharpe: z.number().finite().nullable().optional(),
}).superRefine((evidence, ctx) => {
  const invalid = (message: string) => ctx.addIssue({ code: 'custom', message })
  if (evidence.n_bars < evidence.requested_folds) invalid('Purged bars must cover requested folds')
  const support = [evidence.dependency_rule, evidence.max_price_lag, evidence.embargo, evidence.kept_fold_ordinals]
  const scores = [evidence.mean_oos_sharpe, evidence.mean_oos_hold_sharpe]
  if (evidence.method === 'restricted-pandas-3.0.6-cython-high-purged-equal-weight-continuation-v2') {
    if (evidence.status === 'unsupported' || evidence.dependency_rule !== 'rolling-high-v1' ||
      ![126, 189, 252].includes(evidence.max_price_lag ?? 0)) {
      invalid('Versioned high evidence requires its supported audited dependency recipe')
    }
  } else if (evidence.dependency_rule === 'rolling-high-v1') {
    invalid('High dependency recipe requires its versioned method')
  }
  if (evidence.method === 'restricted-pandas-3.0.6-cython-alpha9-purged-equal-weight-continuation-v3') {
    if (evidence.status === 'unsupported' || evidence.dependency_rule !== 'rolling-alpha9-v1' ||
      ![4, 6, 11].includes(evidence.max_price_lag ?? 0)) {
      invalid('Versioned Alpha9 evidence requires its supported audited dependency recipe')
    }
  } else if (evidence.dependency_rule === 'rolling-alpha9-v1') {
    invalid('Alpha9 dependency recipe requires its versioned method')
  }
  if (evidence.method === 'restricted-pandas-3.0.6-numpy-2.5.4-cython-alpha4-purged-equal-weight-continuation-v4') {
    if (evidence.status === 'unsupported' || evidence.dependency_rule !== 'rolling-alpha4-percentile-v1' ||
      ![5, 9, 21].includes(evidence.max_price_lag ?? 0)) {
      invalid('Versioned Alpha4 evidence requires its supported audited dependency recipe')
    }
  } else if (evidence.dependency_rule === 'rolling-alpha4-percentile-v1') {
    invalid('Alpha4 dependency recipe requires its versioned method')
  }
  if (evidence.method === 'restricted-pandas-3.0.6-numpy-2.5.4-cython-decay-reversal-purged-equal-weight-continuation-v5') {
    if (evidence.status === 'unsupported' || evidence.dependency_rule !== 'rolling-decay-reversal-v1' ||
      ![4, 6, 11].includes(evidence.max_price_lag ?? 0)) {
      invalid('Versioned decay evidence requires its supported audited dependency recipe')
    }
  } else if (evidence.dependency_rule === 'rolling-decay-reversal-v1') {
    invalid('Decay dependency recipe requires its versioned method')
  }
  if (evidence.status === 'unsupported') {
    if (evidence.reason == null || [...support, ...scores].some((value) => value != null)) {
      invalid('Unsupported purged evidence requires only its reason')
    }
    return
  }
  if (evidence.reason != null || support.some((value) => value == null)) {
    invalid('Supported purged evidence requires complete dependency geometry')
    return
  }
  const { max_price_lag: lag, embargo, kept_fold_ordinals: kept } = evidence
  if (lag == null || embargo == null || kept == null) return
  if (embargo !== Math.max(evidence.floor, lag)) invalid('Purged embargo contradicts floor and allocated lag')
  if (evidence.n_bars < evidence.requested_folds) return
  // BigInt avoids unsafe sums/products even when all received counts are safe integers.
  const bars = BigInt(evidence.n_bars), folds = BigInt(evidence.requested_folds), gap = BigInt(embargo)
  const q = bars / folds, r = bars % folds
  const start = (j: bigint) => q * j + (j < r ? j : r)
  let lo = 0n, hi = folds
  while (lo < hi) {
    const j = (lo + hi) / 2n
    const end = start(j) + q + (j < r ? 1n : 0n)
    if (end + gap >= bars) hi = j
    else lo = j + 1n
  }
  const prefix = lo
  lo = 0n
  hi = folds
  while (lo < hi) {
    const j = (lo + hi) / 2n
    if (start(j) > gap) hi = j
    else lo = j + 1n
  }
  const suffix = lo
  const count = prefix + folds - (prefix > suffix ? prefix : suffix)
  let previous = -1
  if (BigInt(kept.length) !== count) invalid('Kept fold cardinality contradicts geometry')
  for (const ordinal of kept) {
    const j = BigInt(ordinal)
    if (ordinal <= previous || j >= folds || !(j < prefix || j >= suffix)) {
      invalid('Kept fold identities contradict geometry')
      break
    }
    previous = ordinal
  }
  if (evidence.status === 'measured') {
    if (count === 0n || scores.some((value) => value == null)) invalid('Measured purged evidence requires kept folds and paired means')
  } else if (count !== 0n || scores.some((value) => value != null)) {
    invalid('No usable folds requires empty geometry and absent means')
  }
})

export const crossSectionalTrialSchema = z.object({
  strategy_name: z.string(),
  observed_sharpe: z.number(),
  deflated_sharpe: z.number(),
  pbo: z.number(),
  parameter_stability_score: z.number(),
  ic_mean: z.number().nullable().optional(),
  ic_t_stat: z.number().nullable().optional(),
  walk_forward_oos_sharpe: z.number().finite().nullable().optional(),
  purged_cv_oos_sharpe: z.number().finite().nullable().optional(),
  purged_diagnostic: purgedDiagnosticSchema.nullable().optional(),
}).superRefine((trial, ctx) => {
  const evidence = trial.purged_diagnostic
  if (evidence == null) return // Historical scalars remain explicitly unpaired.
  if (evidence.status === 'measured'
    ? trial.purged_cv_oos_sharpe == null || trial.purged_cv_oos_sharpe !== evidence.mean_oos_sharpe
    : trial.purged_cv_oos_sharpe != null) {
    ctx.addIssue({ code: 'custom', message: 'Purged scalar contradicts diagnostic status or mean' })
  }
})

export type CrossSectionalTrial = z.infer<typeof crossSectionalTrialSchema>

export const crossSectionalViewSchema = z.object({
  created_at: z.string(),
  universe_size: z.number().int().nonnegative(),
  best_strategy_name: z.string().nullable().optional(),
  graduated: z.boolean(),
  graduate_holdout_sharpe: z.number().nullable().optional(),
  trials: z.array(crossSectionalTrialSchema),
  walk_forward_method: z
    .literal('family-walk-forward-equal-weight-continuation-v1')
    .nullable()
    .optional(),
  walk_forward_hold_sharpe: z.number().finite().nullable().optional(),
  // z.int() also refuses integers outside JavaScript's safe representable range.
  walk_forward_n_bars: z.int().positive().nullable().optional(),
  walk_forward_n_splits: z.int().positive().nullable().optional(),
  // ADR-452: legacy records omit it and were all dollar-neutral.
  weighting: z.enum(['long_short', 'long_only']).optional(),
}).superRefine((view, ctx) => {
  const pairing = [
    view.walk_forward_hold_sharpe,
    view.walk_forward_n_bars,
    view.walk_forward_n_splits,
  ]
  if (view.walk_forward_method == null) {
    if (pairing.some((value) => value != null)) {
      ctx.addIssue({
        code: 'custom',
        message: 'Legacy walk-forward scores cannot carry pairing metadata',
      })
    }
    return
  }
  if (
    view.trials.length === 0 ||
    view.trials.some((trial) => trial.walk_forward_oos_sharpe == null) ||
    pairing.some((value) => value == null)
  ) {
    ctx.addIssue({
      code: 'custom',
      message: 'Attributed walk-forward measurement requires all family means, benchmark and geometry',
    })
  }
  if (
    view.walk_forward_n_bars != null &&
    view.walk_forward_n_splits != null &&
    view.walk_forward_n_bars <= view.walk_forward_n_splits
  ) {
    ctx.addIssue({ code: 'custom', message: 'Walk-forward bars must exceed the number of windows' })
  }
}).superRefine((view, ctx) => {
  const current = view.trials.find((trial) => trial.purged_diagnostic != null)?.purged_diagnostic
  if (current == null) return
  for (const trial of view.trials) {
    const evidence = trial.purged_diagnostic
    if (evidence == null || evidence.n_bars !== current.n_bars ||
      evidence.requested_folds !== current.requested_folds || evidence.floor !== current.floor) {
      ctx.addIssue({ code: 'custom', message: 'Current purged evidence requires a complete common request' })
      break
    }
  }
  if (view.walk_forward_method != null && view.walk_forward_n_bars !== current.n_bars) {
    ctx.addIssue({ code: 'custom', message: 'Purged and attributed walk-forward search bars must agree' })
  }
})

export type CrossSectionalView = z.infer<typeof crossSectionalViewSchema>

// The endpoint returns the view object or null (no hunt yet).
export const crossSectionalResponseSchema = crossSectionalViewSchema.nullable()

// Equity-curve view (backend/app/api/v1/equity-curve, model app/execution/equity_curve.py): one
// dated snapshot of the REAL paper account — absolute equity/cash, position count, and the cumulative
// return since the $100k paper starting equity. Oldest-first. This is the headline "are we making
// money?" series; we validate only what the panel reads and let the backend own the shape.
export const equityPointSchema = z.object({
  timestamp: z.string(),
  equity: z.number(),
  cash: z.number(),
  n_positions: z.number().int().nonnegative(),
  return_since_start: z.number(),
  // Points recorded before benchmark tracking existed are honestly "not measured" (null), never
  // backfilled (ADR-141).
  benchmark_return_since_start: z.number().nullable().optional(),
  alpha_since_start: z.number().nullable().optional(),
})

export type EquityPoint = z.infer<typeof equityPointSchema>

export const equityCurveSchema = z.array(equityPointSchema)

export const paperPositionSchema = z.object({
  symbol: z.string(),
  strategy_name: z.string(),
  parameters: z.record(z.string(), z.union([z.number(), z.number().int()])),
  frozen_at: z.string(),
  score: forwardScoreSchema.nullable().optional(),
  // Lifecycle (ADR-020): managed positions close automatically when the edge decays.
  status: z.enum(['open', 'closed']),
  closed_at: z.string().nullable().optional(),
  exit_reasons: z.array(z.string()),
})

export type PaperPosition = z.infer<typeof paperPositionSchema>

export const paperPortfolioSchema = z.array(paperPositionSchema)

// Pool report (backend/app/api/v1/lab.py, ADR-033): the honest headline over the whole research
// programme. The number that matters is `n_surviving_deflation` out of `n_leaderboard_graduates` —
// how many graduates are distinguishable from best-of-N selection luck. `near_misses` carries each
// candidate's OWN bar, because the bar depends on that candidate's holdout length.
export const nearMissSchema = z.object({
  symbol: z.string(),
  strategy_name: z.string(),
  holdout_sharpe: z.number(),
  bar: z.number(),
  ratio_to_bar: z.number(),
  holdout_years: z.number(),
})

export type NearMiss = z.infer<typeof nearMissSchema>

export const deflationCohortsSchema = z.object({
  n_survivors: z.number().int(),
  n_non_survivors: z.number().int(),
  n_unknown: z.number().int(),
  survivor_mean_forward_sharpe: z.number().nullable().optional(),
  non_survivor_mean_forward_sharpe: z.number().nullable().optional(),
})

export type DeflationCohorts = z.infer<typeof deflationCohortsSchema>

// ADR-043: what an edge must BE for the pipeline to detect it, beside the bar an observation must
// clear. `bar` is what must be OBSERVED; `detectable_sharpe` is the TRUE annualized Sharpe that
// clears it with probability `power`. Their difference is estimation noise — which is why an edge
// sitting exactly at the bar is a coin flip, not a graduate. Null when no graduate fixes a holdout
// length to quote it at.
export const detectionFrontierSchema = z.object({
  n_symbols: z.number().int(),
  holdout_years: z.number(),
  power: z.number(),
  bar: z.number(),
  detectable_sharpe: z.number(),
  standard_error: z.number(),
})

export type DetectionFrontier = z.infer<typeof detectionFrontierSchema>

export const poolReportSchema = z.object({
  n_experiments: z.number().int(),
  n_symbols: z.number().int(),
  n_trials: z.number().int(),
  n_graduate_experiments: z.number().int(),
  n_leaderboard_graduates: z.number().int(),
  n_surviving_deflation: z.number().int(),
  near_misses: z.array(nearMissSchema),
  n_open_positions: z.number().int(),
  frontier: detectionFrontierSchema.nullable().default(null),
  book: deflationCohortsSchema,
})

export type PoolReport = z.infer<typeof poolReportSchema>

// The gate's measured behaviour on symbols with NO EDGE by construction (ADR-036/037), written by
// the null-calibration workflow. `false_graduation_rate` is a Type-I error for the WHOLE pipeline —
// search, DSR, PBO, MinTRL, holdout and beat-buy-and-hold together — which no single component's
// guarantee implies. ADR-044 fingerprints both the gate and the resolved hypothesis family: a
// catalog/grid change alters the procedure even when every threshold stays fixed.
// Presentation-only comparison; the backend owns the compatibility verdict.
const calibrationStatusSchema = z.enum(['MATCHED', 'DIFFERENT', 'UNKNOWN'])
export const calibrationCompatibilitySchema = z.object({
  status: calibrationStatusSchema,
  search: calibrationStatusSchema,
  gate: calibrationStatusSchema,
  history: calibrationStatusSchema,
  reasons: z.array(z.string()),
  reference: z.object({
    search_config_version: z.string(),
    gate_config_version: z.string(),
    n_bars: z.number().int().positive(),
    strategy_names: z.array(z.string()),
    n_per_param: z.number().int(),
    refine: z.boolean(),
    refine_span: z.number(),
    select_by: z.enum(['observed', 'walk_forward']),
  }).nullable(),
})
export type CalibrationCompatibility = z.infer<typeof calibrationCompatibilitySchema>

export const nullCalibrationSchema = z.object({
  compatibility: calibrationCompatibilitySchema.nullable().optional(),
  n_symbols: z.number().int(),
  n_graduates: z.number().int(),
  false_graduation_rate: z.number().min(0).max(1),
  n_clear_deflation_bar: z.number().int(),
  deflation_bar: z.number(),
  max_deflated_sharpe: z.number(),
  max_holdout_sharpe: z.number().nullable(),
  holdout_years: z.array(z.number()).default([]),
  n_bars: z.array(z.number().int()).default([]),
  walk_forward_oos_sharpes: z.array(z.number()).default([]),
  purged_cv_oos_sharpes: z.array(z.number()).default([]),
  gate_config_version: z.string(),
  search_config_version: z.string().default('legacy-unspecified'),
  null_mode: z.string(),
})

export type NullCalibration = z.infer<typeof nullCalibrationSchema>

// ADR-051/064/068: one statistic of the pool read against one null mode. `comparable` is the
// load-bearing field — a difference between two measurements that resolved different search
// families, or were judged on different history lengths, is not a finding — and `matched_n` /
// `matched_n_bars` are the subset the real median was actually taken over. A row whose `statistic`
// ends in "excess" is the drift-controlled form: each side differenced against what holding its own
// series across the same test blocks earned. Absent, never zero, until both sides measured it.
// ADR-072: only that centered row is read two-sided — `real_below_null_p5` is false by
// construction on the raw rows, where a low real median is a fact about drift, not about the search.
export const nullComparisonSchema = z.object({
  statistic: z.string(),
  null_mode: z.string(),
  real_n: z.number().int(),
  real_median: z.number(),
  null_n: z.number().int(),
  null_median: z.number(),
  null_p95: z.number(),
  null_p5: z.number().default(0),
  real_exceeds_null_p95: z.boolean(),
  real_below_null_p5: z.boolean().default(false),
  // ADR-075: a 95% interval for real_median - null_median with the real side clustered BY SYMBOL.
  // It sizes whether the two central tendencies differ, not whether one symbol could look like
  // this, so it is rendered BESIDE the verdict. Null on the raw rows, where it would size a drift
  // gap. It is a LOWER BOUND on its own width — the symbols share one calendar window.
  difference_ci_low: z.number().nullable().default(null),
  difference_ci_high: z.number().nullable().default(null),
  difference_n_clusters: z.number().int().default(0),
  comparable: z.boolean(),
  mismatch: z.string().default(''),
  matched_n: z.number().int().default(0),
  matched_n_bars: z.number().nullable().default(null),
})

export type NullComparison = z.infer<typeof nullComparisonSchema>

// ADR-074: what ADR-063's longer search window did to the finalist the search picks, paired WITHIN
// symbol across the 6,000-bar split. `oos_delta_*` is a SURROGATE — each side is denominated in its
// own window's drift (ADR-068) — and `excess_delta_*` is the criterion, null until both windows of a
// symbol carry the paired benchmark. Null is NOT MEASURED, never a delta of zero.
export const windowComparisonSchema = z.object({
  n_symbols: z.number().int(),
  short_n_bars: z.number().int(),
  long_n_bars: z.number().int(),
  oos_delta_median: z.number(),
  oos_delta_ci_low: z.number(),
  oos_delta_ci_high: z.number(),
  in_sample_delta_median: z.number(),
  in_sample_delta_ci_low: z.number(),
  in_sample_delta_ci_high: z.number(),
  n_finalist_changed: z.number().int(),
  excess_n: z.number().int().default(0),
  excess_delta_median: z.number().nullable().default(null),
  excess_delta_ci_low: z.number().nullable().default(null),
  excess_delta_ci_high: z.number().nullable().default(null),
})

export type WindowComparison = z.infer<typeof windowComparisonSchema>

// ADR-076/077: the FROZEN answer to the question `windowComparisonSchema` reports a surrogate for.
// `sample` is the 200 symbols pre-registered and committed before any of them was searched;
// `criterion` is read at `criterion_alpha`, the Pocock two-look boundary, and it is look 2 of 2 —
// the sequence is closed. `at_look_one_alpha` is the same estimator at the 0.05 look 1 used, kept
// alongside so a 0.0294 band is never compared to a 95% one. Parsed, never derived.
export const windowExperimentSchema = z.object({
  sample: z.array(z.string()),
  criterion_alpha: z.number(),
  criterion: windowComparisonSchema,
  at_look_one_alpha: windowComparisonSchema,
})

export type WindowExperiment = z.infer<typeof windowExperimentSchema>

// ADR-308: retain closed reference metadata; scientific coherence belongs to the backend.
export const ar1ReferenceSchema = z.discriminatedUnion('method', [
  z.object({ method: z.literal('ar1_phi_lag_sign_v1'), drift: z.null() }).strict(),
  z.object({ method: z.literal('ar1_conditional_mean_sign_v1'), drift: z.number() }).strict(),
])

// ADR-313: transport the declared law; the backend owns scientific coherence/ranges.
export const bandReferenceSchema = z.object({
  method: z.literal('band_conditional_simple_mean_sign_zero_start_v1'),
  drift: z.number(),
  total_vol: z.number(),
  start_price: z.number(),
}).strict()

// ADR-041/042/053: one cell of a power sweep — a planted process at one effect size, judged at its
// own N. `phi` indexes an AR(1) sweep and `half_life` a band-reversion one; exactly one is set.
export const powerCellSchema = z.object({
  ar1_reference: ar1ReferenceSchema.nullable().optional(),
  band_reference: bandReferenceSchema.nullable().optional(),
  n_symbols: z.number().int(),
  n_detected: z.number().int(),
  detection_rate: z.number().min(0).max(1),
  n_clear_deflation_bar: z.number().int(),
  deflation_bar: z.number(),
  edge: z.string(),
  phi: z.number().nullable().default(null),
  half_life: z.number().nullable().default(null),
  deviation_share: z.number().nullable().optional(),
  oracle_sharpes: z.array(z.number()).default([]),
  // ADR-055: the same oracle charged the 10bp turnover cost every catalog finalist paid.
  // Empty for a cell measured before the correction — which must read as unmeasured, not as
  // an oracle of zero.
  net_oracle_sharpes: z.array(z.number()).default([]),
  finalist_observed_sharpes: z.array(z.number()).default([]),
  gate_pass_counts: z.record(z.string(), z.number()).default({}),
  n_bars: z.array(z.number()).default([]),
  // ADR-045/055: computed by the backend and served, not re-derived here. The net ratio is
  // null when the net oracle is inside its own Sharpe standard error — a planted edge costs
  // have eaten has no achievable size to express a fraction of.
  capture_ratio: z.number().nullable().default(null),
  net_capture_ratio: z.number().nullable().default(null),
  // ADR-059: the same net ratio split by catalog category. On a planted reversion the overall
  // ratio can be a trend strategy fitting the level, so the matched category's row is the one
  // that says whether anything trading the process kept any of it. Served, never re-derived.
  net_capture_by_category: z.record(z.string(), z.number()).default({}),
  // ADR-061: the oracle a causal filter could form from prices alone, and capture against it.
  // Empty/null on an AR(1) cell — its state IS the observed return, so no correction applies.
  achievable_oracle_sharpes: z.array(z.number()).default([]),
  achievable_capture_ratio: z.number().nullable().default(null),
  gate_config_version: z.string(),
  search_config_version: z.string().default('legacy-unspecified'),
})

export type PowerCell = z.infer<typeof powerCellSchema>

export const powerSweepSchema = z.object({
  ar1_reference: ar1ReferenceSchema.nullable().optional(),
  band_reference: bandReferenceSchema.nullable().optional(),
  compatibility: calibrationCompatibilitySchema.nullable().optional(),
  edge: z.string(),
  gate_config_version: z.string(),
  search_config_version: z.string(),
  n_bars: z.number().int(),
  cells: z.array(powerCellSchema),
})

export type PowerSweep = z.infer<typeof powerSweepSchema>

// Idea ledger (ADR-589, backend/app/api/v1/idea_ledger.py): every idea fixed in advance and what
// happened to it. A null p-value is withheld or was never computed; `outcome` says which.
export const ideaVerdictSchema = z.enum([
  'rejected',
  'supported',
  'lead',
  'waiting',
  'disputed',
  'quarantined',
])

export type IdeaVerdict = z.infer<typeof ideaVerdictSchema>

export const ledgerIdeaSchema = z.object({
  name: z.string(),
  reason: z.string(),
  settings: z.number().int().positive(),
  screen_p: z.number().nullable(),
  later_p: z.number().nullable(),
  outcome: z.string(),
  verdict: ideaVerdictSchema,
})

export type LedgerIdea = z.infer<typeof ledgerIdeaSchema>

export const ideaLedgerSchema = z.object({
  ideas: z.number().int().nonnegative(),
  settings: z.number().int().nonnegative(),
  batches: z.array(
    z.object({ title: z.string(), protocol: z.string(), ideas: z.array(ledgerIdeaSchema) }),
  ),
})

export type IdeaLedger = z.infer<typeof ideaLedgerSchema>

// Company pages (ADR-593, backend/app/api/v1/companies.py). Returns are yearly, over three years, at
// the price on the page's own date.
export const companySchema = z.object({
  symbol: z.string(),
  name: z.string(),
  folder: z.string(),
  day: z.string(),
  price: z.number(),
  base: z.number(),
  corrected_base: z.number().nullable(),
  worst: z.number(),
  ceiling: z.number(),
  view: z.string(),
  shortlisted: z.boolean(),
  passes_corrected: z.boolean(),
})

export type Company = z.infer<typeof companySchema>

export const companiesSchema = z.object({
  total: z.number().int().nonnegative(),
  shortlisted: z.number().int().nonnegative(),
  passing_corrected: z.number().int().nonnegative(),
  companies: z.array(companySchema),
})

export type Companies = z.infer<typeof companiesSchema>
