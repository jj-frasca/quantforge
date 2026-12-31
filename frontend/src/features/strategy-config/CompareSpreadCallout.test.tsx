import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'

import type { BacktestResponse } from '../../types/backtest'
import { CompareSpreadCallout } from './CompareSpreadCallout'
import type { CompareRow } from './useCompareBacktests'

const successWithSharpe = (sharpe: number): CompareRow => ({
  status: 'success',
  data: {
    symbol: 'AAPL',
    strategy_name: 'sma_crossover',
    parameters: { fast: 20, slow: 50 },
    n_trades: 0,
    cost_rate: 0,
    metrics: {
      sharpe,
      max_drawdown: -0.1,
      total_return: 0.1,
      annualized_return: 0.05,
      annualized_vol: 0.08,
      sortino: 1.9,
      calmar: 1.0,
      sharpe_ci: null,
    },
    equity_curve: [],
    buy_and_hold_curve: [],
    buy_and_hold_total_return: 0,
    drawdown_curve: [],
    rolling_sharpe_curve: [],
    rolling_sharpe_window: 60,
    return_distribution: { bins: [], skewness: 0, kurtosis: 0 },
    trade_markers: [],
    benchmark_comparison: null,
  } as BacktestResponse,
})

const failure: CompareRow = { status: 'error', error: new Error('failed') }

test('renders nothing when fewer than 2 successful results — no spread to describe', () => {
  // 1 row is just a backtest; spread is undefined. Renders nothing so we don't
  // print a misleading "Sharpe spread: 0.00" callout that suggests stability.
  const { container } = render(
    <CompareSpreadCallout results={[successWithSharpe(0.9), failure]} />,
  )
  expect(container.firstChild).toBeNull()
})

test('renders the min/max Sharpe and spread for >= 2 successful rows', () => {
  render(
    <CompareSpreadCallout
      results={[
        successWithSharpe(0.3),
        successWithSharpe(1.2),
        successWithSharpe(0.6),
      ]}
    />,
  )
  const callout = screen.getByRole('region', { name: /sharpe spread/i })
  expect(callout).toHaveTextContent(/0\.30/)
  expect(callout).toHaveTextContent(/1\.20/)
  // Spread = max - min = 0.90 → user-readable.
  expect(callout).toHaveTextContent(/0\.90/)
})

const withDates = (sharpe: number, dates: string[]): CompareRow => {
  const row = successWithSharpe(sharpe)
  if (row.status === 'success') {
    row.data.equity_curve = dates.map((timestamp_utc) => ({ timestamp_utc, equity: 100 }))
  }
  return row
}

const first = '2024-01-01T00:00:00Z'
const last = '2024-01-05T00:00:00Z'

test('a wide spread on matching timestamps says nothing about price identity or cause', () => {
  render(
    <CompareSpreadCallout results={[
      withDates(0.2, [first, last]),
      failure,
      withDates(1, ['2024-01-01T00:00:00.000+00:00', last]),
    ]} />,
  )
  const callout = screen.getByRole('region', { name: /sharpe spread/i })
  expect(callout).toHaveTextContent('Sharpe spread: 0.80')
  expect(callout).toHaveTextContent(/same returned dates/i)
  expect(callout).toHaveTextContent(/do not establish complete histories or identical prices/i)
  expect(callout).not.toHaveTextContent(/parameter sensitivity|small param changes/i)
})

test.each([
  { dates: [] },
  { dates: [first] },
  { dates: [first, first, last] },
  { dates: [last, first] },
  { dates: [first, '2024-01-03T00:00:00', last] },
  { dates: [first, '2024-01-03T24:00:00Z', last] },
  { dates: [first, '2024-01-03T00:00:00-04:60', last] },
  { dates: [first, 'unavailable', last] },
])('does not assume two ambiguous histories match: $dates', ({ dates }) => {
  render(<CompareSpreadCallout results={[withDates(0, dates), withDates(1, dates)]} />)
  const callout = screen.getByRole('region', { name: /sharpe spread/i })
  expect(callout).toHaveTextContent(/missing or ambiguous/i)
  expect(callout).not.toHaveTextContent(/parameter sensitivity|same returned dates/i)
})

test('same dates and counts can hide different timestamps, even with a narrow spread', () => {
  render(
    <CompareSpreadCallout results={[
      withDates(0.85, [first, '2024-01-03T00:00:00.000001Z', last]),
      withDates(1.05, [first, '2024-01-03T00:00:00.000002Z', last]),
    ]} />,
  )
  const callout = screen.getByRole('region', { name: /sharpe spread/i })
  expect(callout).toHaveTextContent('Sharpe spread: 0.20')
  expect(callout).toHaveTextContent(/different returned dates/i)
  expect(callout).not.toHaveTextContent(/parameter sensitivity/i)
})
