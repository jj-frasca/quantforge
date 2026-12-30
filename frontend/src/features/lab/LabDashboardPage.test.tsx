import { screen, waitForElementToBeRemoved } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'

import { server } from '../../test/server'
import { renderWithClient } from '../../test/utils'
import { LabDashboardPage } from './LabDashboardPage'

const leaderboardRows = [
  {
    symbol: 'CRM',
    strategy_name: 'trend_filtered_mean_reversion',
    deflated_sharpe: 0.28,
    graduated: true,
    holdout_sharpe: 0.44,
    survives_universe_deflation: false,
  },
]

const positions = [
  {
    symbol: 'CRM',
    strategy_name: 'trend_filtered_mean_reversion',
    parameters: { window: 20 },
    frozen_at: '2026-07-06T00:00:00Z',
    status: 'open',
    closed_at: null,
    exit_reasons: [],
    score: {
      forward_bars: 2,
      forward_return: 0.08,
      forward_sharpe: 0.9,
      buy_and_hold_return: -0.146,
      buy_and_hold_sharpe: -0.4,
      beats_buy_and_hold: true,
      forward_trades: 7,
      as_of: '2026-07-08T00:00:00Z',
      forward_equity: [
        { timestamp: '2026-07-07T00:00:00Z', strategy_equity: 1.02, buy_and_hold_equity: 0.99 },
        { timestamp: '2026-07-08T00:00:00Z', strategy_equity: 1.08, buy_and_hold_equity: 0.854 },
      ],
    },
  },
]

test('renders the leaderboard and paper portfolio from the endpoints', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json(leaderboardRows)),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json(positions)),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByLabelText('leaderboard')).toBeInTheDocument()
  expect(await screen.findByLabelText('paper portfolio')).toBeInTheDocument()
  // Both sections render the CRM position/row.
  expect(screen.getAllByRole('cell', { name: 'CRM' }).length).toBeGreaterThanOrEqual(2)
  expect(screen.getByText(/1 of 1 position beating buy-and-hold/i)).toBeInTheDocument()
  // The real forward equity curve renders once ≥2 forward bars have accrued (ADR-023).
  expect(screen.getByLabelText('equity curve CRM')).toBeInTheDocument()
})

test('draws open positions at once and closed ones on request', async () => {
  const closed = { ...positions[0], symbol: 'LOW', status: 'closed', closed_at: '2026-07-08T00:00:00Z' }
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json(leaderboardRows)),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json([closed, ...positions])),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByLabelText('equity curve CRM')).toBeInTheDocument()
  expect(screen.queryByLabelText('equity curve LOW')).not.toBeInTheDocument()
  await userEvent.click(screen.getByRole('button', { name: 'Show the curves of 1 closed position' }))
  expect(screen.getByLabelText('equity curve LOW')).toBeInTheDocument()
  await userEvent.click(screen.getByRole('button', { name: 'Hide the curves of 1 closed position' }))
  expect(screen.queryByLabelText('equity curve LOW')).not.toBeInTheDocument()
})

test('renders empty states when both endpoints return no data', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json([])),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json([])),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByText(/no strategies in the leaderboard yet/i)).toBeInTheDocument()
  expect(screen.getByText(/no paper positions yet/i)).toBeInTheDocument()
})

test('shows an error message when the leaderboard endpoint fails', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => new HttpResponse(null, { status: 500 })),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json([])),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByText(/could not load the leaderboard/i)).toBeInTheDocument()
})

test('shows an error message when the paper-portfolio endpoint fails', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json([])),
    http.get('/api/v1/paper-portfolio', () => new HttpResponse(null, { status: 500 })),
  )
  renderWithClient(<LabDashboardPage />)

  expect(
    await screen.findByText(/could not load the paper portfolio.*failed \(500\)/i),
  ).toBeInTheDocument()
})

test('shows a loading indicator while the portfolio is pending', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json([])),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json(positions)),
  )
  renderWithClient(<LabDashboardPage />)

  // The pending status is shown first, then removed once data arrives.
  await waitForElementToBeRemoved(() => screen.queryByText(/loading paper portfolio/i))
  expect(await screen.findByLabelText('paper portfolio')).toBeInTheDocument()
})

const poolReport = {
  n_experiments: 3208,
  n_symbols: 607,
  n_trials: 115009,
  n_graduate_experiments: 206,
  n_leaderboard_graduates: 40,
  n_surviving_deflation: 0,
  near_misses: [],
  n_open_positions: 21,
  book: {
    n_survivors: 0,
    n_non_survivors: 0,
    n_unknown: 21,
    survivor_mean_forward_sharpe: null,
    non_survivor_mean_forward_sharpe: null,
  },
}

test('leads the dashboard with the universe-deflation headline (ADR-033)', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json(leaderboardRows)),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json(positions)),
    http.get('/api/v1/pool-report', () => HttpResponse.json(poolReport)),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByTestId('deflation-survivors')).toHaveTextContent('0 of 40')
  expect(screen.getByRole('status')).toHaveTextContent(/not distinguishable from selection luck/i)
})

test('the dashboard still renders when the pool report is unavailable', async () => {
  // The headline is a summary, not a precondition — a failing report must not take the page down.
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json(leaderboardRows)),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json(positions)),
    http.get('/api/v1/pool-report', () => new HttpResponse(null, { status: 500 })),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByLabelText('leaderboard')).toBeInTheDocument()
  expect(screen.queryByTestId('deflation-survivors')).toBeNull()
})

test('surfaces the measured false-graduation rate alongside the headline (ADR-036/037)', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json(leaderboardRows)),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json(positions)),
    http.get('/api/v1/pool-report', () => HttpResponse.json(poolReport)),
    http.get('/api/v1/null-calibration', () =>
      HttpResponse.json([
        {
          n_symbols: 200,
          n_graduates: 2,
          false_graduation_rate: 0.01,
          n_clear_deflation_bar: 0,
          deflation_bar: 2.11,
          max_deflated_sharpe: 0.92,
          max_holdout_sharpe: 0.85,
          holdout_years: [2.4],
          walk_forward_oos_sharpes: [],
          purged_cv_oos_sharpes: [],
          gate_config_version: 'v1',
          null_mode: 'iid_normal',
        },
      ]),
    ),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByLabelText('gate calibration')).toBeInTheDocument()
  expect(screen.getByText('1.00%')).toBeInTheDocument()
  expect(screen.getByText(/Current default comparison unknown/)).toBeInTheDocument()
})

test('the dashboard still renders when the gate has never been calibrated', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json(leaderboardRows)),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json(positions)),
    http.get('/api/v1/pool-report', () => HttpResponse.json(poolReport)),
    http.get('/api/v1/null-calibration', () => HttpResponse.json([])),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByLabelText('leaderboard')).toBeInTheDocument()
  expect(screen.queryByLabelText('gate calibration')).toBeNull()
})

test('shows the power calibration panel once the endpoint has data (ADR-041/042/053)', async () => {
  // No test on this page had ever supplied /api/v1/power-calibration data, so the
  // `power.data && <GatePowerPanel />` wiring itself was unverified end to end.
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json([])),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json([])),
    http.get('/api/v1/power-calibration', () =>
      HttpResponse.json([
        {
          edge: 'ar1',
          ar1_reference: { method: 'ar1_conditional_mean_sign_v1', drift: 1e-12 },
          gate_config_version: 'v1',
          search_config_version: 'abcdef0123456789',
          n_bars: 5400,
          cells: [
            {
              n_symbols: 50,
              n_detected: 32,
              detection_rate: 0.64,
              n_clear_deflation_bar: 32,
              deflation_bar: 2.11,
              edge: 'ar1',
              ar1_reference: { method: 'ar1_conditional_mean_sign_v1', drift: 1e-12 },
              phi: 0.3,
              gate_config_version: 'v1',
            },
          ],
        },
      ]),
    ),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByLabelText('gate power')).toBeInTheDocument()
  expect(screen.getByText('64%')).toBeInTheDocument()
  expect(screen.getByText(/conditional-mean sign reference/)).toHaveTextContent('drift 1e-12')
})

test('shows the window comparison panel once the endpoint has data (ADR-074)', async () => {
  // Same gap as the power-calibration wiring above, for /api/v1/window-comparison.
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json([])),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json([])),
    http.get('/api/v1/window-comparison', () =>
      HttpResponse.json({
        n_symbols: 368,
        short_n_bars: 5446,
        long_n_bars: 9232,
        oos_delta_median: -0.038,
        oos_delta_ci_low: -0.06,
        oos_delta_ci_high: -0.009,
        in_sample_delta_median: 0.012,
        in_sample_delta_ci_low: -0.005,
        in_sample_delta_ci_high: 0.034,
        n_finalist_changed: 257,
      }),
    ),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByLabelText('window comparison')).toBeInTheDocument()
  expect(screen.getByText(/257 of 368/)).toBeInTheDocument()
})

test('leads with how the pool reads against a no-edge surrogate', async () => {
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json([])),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json([])),
    http.get('/api/v1/null-comparison', () =>
      HttpResponse.json([
        {
          statistic: 'walk-forward',
          null_mode: 'bootstrap:SPY',
          real_n: 2427,
          real_median: 0.542,
          null_n: 200,
          null_median: 0.652,
          null_p95: 0.983,
          real_exceeds_null_p95: false,
          comparable: true,
          mismatch: '',
          matched_n: 2427,
          matched_n_bars: 5445,
        },
      ]),
    ),
  )
  renderWithClient(<LabDashboardPage />)

  expect(await screen.findByLabelText('null comparison')).toBeInTheDocument()
  expect(screen.getByText(/does not separate/i)).toBeInTheDocument()
})

const context = (status: 'MATCHED' | 'DIFFERENT' | 'UNKNOWN') => ({
  status, search: status, gate: status, history: status,
  reasons: ['Manual comparison reason.'],
  reference: {
    search_config_version: 'current-search', gate_config_version: 'current-gate', n_bars: 7400,
    strategy_names: ['manual'], n_per_param: 3, refine: true, refine_span: 0.25,
    select_by: 'observed' as const,
  },
})

test('passes authoritative null/power compatibility through the dashboard client', async () => {
  server.use(
    http.get('/api/v1/null-calibration', () => HttpResponse.json([{
      n_symbols: 1, n_graduates: 0, false_graduation_rate: 0, n_clear_deflation_bar: 0,
      deflation_bar: 2, max_deflated_sharpe: -0.1, max_holdout_sharpe: null,
      gate_config_version: 'recorded-gate', null_mode: 'manual', compatibility: context('DIFFERENT'),
    }])),
    http.get('/api/v1/power-calibration', () => HttpResponse.json([{
      edge: 'ar1', gate_config_version: 'recorded-gate', search_config_version: 'recorded-search',
      n_bars: 5400, cells: [], compatibility: context('MATCHED'),
    }])),
  )
  renderWithClient(<LabDashboardPage />)
  expect(await screen.findByText(/Different procedure or history/)).toBeInTheDocument()
  expect(await screen.findByText(/Matches current default/)).toBeInTheDocument()
})

test('retains corrected band law and cell coordinates through the power endpoint', async () => {
  const band_reference = { method: 'band_conditional_simple_mean_sign_zero_start_v1',
    drift: -1e-12, total_vol: 0.01, start_price: 100 }
  server.use(
    http.get('/api/v1/leaderboard', () => HttpResponse.json([])),
    http.get('/api/v1/paper-portfolio', () => HttpResponse.json([])),
    http.get('/api/v1/power-calibration', () => HttpResponse.json([{
      edge: 'band_reversion', band_reference, gate_config_version: 'v1',
      search_config_version: 'abcdef0123456789', n_bars: 5400,
      cells: [{ edge: 'band_reversion', band_reference, half_life: 5, deviation_share: 0.5,
        n_symbols: 50, n_detected: 32, detection_rate: 0.64, n_clear_deflation_bar: 32,
        deflation_bar: 2.11, gate_config_version: 'v1', oracle_sharpes: [3.9],
        net_oracle_sharpes: [2.9], achievable_oracle_sharpes: [0.94], net_capture_ratio: 1.034 }],
    }]))
  )
  renderWithClient(<LabDashboardPage />)
  expect(await screen.findByLabelText('gate power')).toBeInTheDocument()
  expect(screen.getByText(/conditional simple-return mean-sign references/)).toHaveTextContent(
    'drift -1e-12, total_vol 0.01, start_price 100')
  expect(screen.getAllByText('half-life 5, deviation share 0.5')).toHaveLength(1)
  expect(screen.getByText('+0.94')).toBeInTheDocument()
  expect(screen.getByText('103.4%')).toBeInTheDocument()
  expect(screen.getByText('64%')).toBeInTheDocument()
})
