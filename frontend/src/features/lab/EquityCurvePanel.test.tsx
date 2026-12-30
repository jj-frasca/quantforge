import { screen, waitForElementToBeRemoved } from '@testing-library/react'
import { http, HttpResponse } from 'msw'

import { server } from '../../test/server'
import { renderWithClient } from '../../test/utils'
import { EquityCurvePanel } from './EquityCurvePanel'

const curve = [
  {
    timestamp: '2026-08-01T00:00:00Z',
    equity: 100000.0,
    cash: 100000.0,
    n_positions: 0,
    return_since_start: 0.0,
  },
  {
    timestamp: '2026-08-05T02:07:04.170565Z',
    equity: 92488.99,
    cash: 60917.07,
    n_positions: 3,
    return_since_start: -0.0751101,
  },
]

test('renders the headline current equity and return since the $100k start', async () => {
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json(curve)))
  renderWithClient(<EquityCurvePanel />)

  // Latest snapshot drives the headline — the honest "are we making money?" number.
  expect(await screen.findByText('$92,488.99')).toBeInTheDocument()
  expect(screen.getByText(/-7\.51% since \$100k start/)).toBeInTheDocument()
  // Latest values surface: cash + open research-book entries + as-of date.
  expect(screen.getByText(/as of 2026-08-05 · cash \$60,917\.07 · 3 open research-book entries/)).toBeInTheDocument()
})

test('renders a positive-return, single-entry headline with the "pass" badge and no plural', async () => {
  const positiveSingle = [
    curve[0],
    {
      timestamp: '2026-08-06T00:00:00Z',
      equity: 101_500.25,
      cash: 101_500.25,
      n_positions: 1,
      return_since_start: 0.015,
    },
  ]
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json(positiveSingle)))
  renderWithClient(<EquityCurvePanel />)

  expect(await screen.findByText('$101,500.25')).toBeInTheDocument()
  expect(screen.getByText(/\+1\.50% since \$100k start/)).toBeInTheDocument()
  expect(screen.getByText(/as of 2026-08-06 · cash \$101,500\.25 · 1 open research-book entry$/)).toBeInTheDocument()
  expect(screen.getByText(/\+1\.50% since \$100k start/).closest('.status-badge')).toHaveClass(
    'pass',
  )
})

test('renders zero open research-book entries for a recorded snapshot', async () => {
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json([curve[0]])))
  renderWithClient(<EquityCurvePanel />)

  expect(await screen.findByText(/cash \$100,000\.00 · 0 open research-book entries$/)).toBeInTheDocument()
})

test('distinguishes both equity baselines, SPY closes and the stored spread', async () => {
  const withAlpha = [
    { ...curve[0], equity: 90000 },
    {
      timestamp: '2026-09-26T06:36:04.077375Z',
      equity: 86050.87,
      cash: 57784.08,
      n_positions: 12,
      return_since_start: -0.1394913,
      benchmark_return_since_start: 0.0045189,
      alpha_since_start: -0.0741096,
    },
  ]
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json(withAlpha)))
  renderWithClient(<EquityCurvePanel />)

  expect(await screen.findByText('Equity since first snapshot -4.39%')).toBeInTheDocument()
  expect(screen.getByText('-13.95% since $100k start')).toBeInTheDocument()
  expect(screen.getByText('SPY completed-close change +0.45%')).toBeInTheDocument()
  expect(screen.getByText('Recorded spread -7.41 pp').closest('.status-badge')).toHaveClass('muted')
})

test('omits the alpha badge when the benchmark has not been measured yet', async () => {
  // Points recorded before benchmark tracking existed are honestly "not measured" (null), never
  // backfilled -- the panel must not fabricate a 0% or otherwise misleading alpha for them.
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json(curve)))
  renderWithClient(<EquityCurvePanel />)

  await screen.findByText('$92,488.99')
  expect(screen.queryByText(/Recorded spread/)).not.toBeInTheDocument()
  expect(screen.queryByText(/SPY completed-close change/)).not.toBeInTheDocument()
})

test('renders the empty state when no snapshot has been recorded', async () => {
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json([])))
  renderWithClient(<EquityCurvePanel />)

  expect(await screen.findByText(/no equity snapshots yet/i)).toBeInTheDocument()
})

test('renders the single-point headline and defers the curve until a second snapshot', async () => {
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json([curve[1]])))
  renderWithClient(<EquityCurvePanel />)

  expect(await screen.findByText('$92,488.99')).toBeInTheDocument()
  expect(screen.getByText(/renders once a second snapshot accrues/i)).toBeInTheDocument()
})

test('shows an error message when the equity-curve endpoint fails', async () => {
  server.use(http.get('/api/v1/equity-curve', () => new HttpResponse(null, { status: 500 })))
  renderWithClient(<EquityCurvePanel />)

  expect(await screen.findByText(/could not load the equity curve/i)).toBeInTheDocument()
})

test('shows a loading indicator while the equity curve is pending', async () => {
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json(curve)))
  renderWithClient(<EquityCurvePanel />)

  await waitForElementToBeRemoved(() => screen.queryByText(/loading equity curve/i))
  expect(await screen.findByText('$92,488.99')).toBeInTheDocument()
})

test('says how old the newest snapshot is when updates have stopped', async () => {
  server.use(http.get('/api/v1/equity-curve', () => HttpResponse.json(curve)))
  renderWithClient(<EquityCurvePanel />)

  expect(await screen.findByText(/^These figures are \d+ days old\.$/)).toBeInTheDocument()
  expect(screen.getByText(/last updated on 2026-08-05/)).toBeInTheDocument()
})
