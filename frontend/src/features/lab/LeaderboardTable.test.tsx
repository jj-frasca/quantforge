import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'

import type { LeaderboardRow } from '../../types/lab'
import { LeaderboardTable } from './LeaderboardTable'

const graduate: LeaderboardRow = {
  symbol: 'CRM',
  strategy_name: 'trend_filtered_mean_reversion',
  deflated_sharpe: 0.28,
  graduated: true,
  holdout_sharpe: 0.44,
  survives_universe_deflation: false,
}

const reject: LeaderboardRow = {
  symbol: 'SPY',
  strategy_name: 'donchian_breakout',
  deflated_sharpe: -0.12,
  graduated: false,
  holdout_sharpe: null,
  survives_universe_deflation: null,
}

test('renders a row per strategy with symbol, strategy and deflated Sharpe', () => {
  render(<LeaderboardTable rows={[graduate, reject]} />)
  expect(screen.getByRole('cell', { name: 'CRM' })).toBeInTheDocument()
  expect(screen.getByRole('cell', { name: 'trend_filtered_mean_reversion' })).toBeInTheDocument()
  expect(screen.getByRole('cell', { name: '0.28' })).toBeInTheDocument()
})

test('says each row is the best of many strategies, and counts the graduates', () => {
  render(<LeaderboardTable rows={[graduate, reject]} />)
  // One row per symbol: calling it "2 strategies tested" would hide how many were tried.
  expect(screen.getByText(/best strategy found for each of 2 symbols/i)).toBeInTheDocument()
  expect(screen.getByText(/1 graduate\b/i)).toBeInTheDocument()
})

test('marks graduate rows and shows the deflation verdict honestly', () => {
  render(<LeaderboardTable rows={[graduate]} />)
  const gradRow = screen.getByRole('cell', { name: 'CRM' }).closest('tr')
  expect(gradRow).toHaveClass('graduated')
  // Graduated per-symbol but does NOT survive cross-symbol selection deflation.
  expect(screen.getByText('selection-lucky')).toBeInTheDocument()
  expect(screen.getByText('graduate')).toBeInTheDocument()
})

test('shows "survives" for a graduate that clears universe deflation', () => {
  // graduate/reject above only ever cover false/null — the true (honestly rare) case
  // was never rendered.
  render(<LeaderboardTable rows={[{ ...graduate, survives_universe_deflation: true }]} />)
  expect(screen.getByText('survives')).toBeInTheDocument()
})

test('shows an em dash for null holdout / deflation on rejected rows', () => {
  render(<LeaderboardTable rows={[reject]} />)
  const rejectRow = screen.getByRole('cell', { name: 'SPY' }).closest('tr')
  expect(rejectRow).not.toHaveClass('graduated')
  expect(screen.getByText('rejected')).toBeInTheDocument()
  // holdout Sharpe + deflation both render em dashes for a non-graduate.
  expect(screen.getAllByText('—').length).toBeGreaterThanOrEqual(2)
})

test('renders an empty state when there are no rows', () => {
  render(<LeaderboardTable rows={[]} />)
  expect(screen.getByText(/no strategies in the leaderboard yet/i)).toBeInTheDocument()
})

test('keeps a long list short until the reader asks for all of it', async () => {
  const rows = Array.from({ length: 60 }, (_, i) => ({
    ...(i < 41 ? graduate : reject),
    symbol: `S${i}`,
  }))
  render(<LeaderboardTable rows={rows} />)
  expect(screen.getAllByRole('row')).toHaveLength(1 + 25)
  expect(screen.getByText(/41 graduates/)).toBeInTheDocument()

  const button = screen.getByRole('button', { name: 'Show all 60 symbols' })
  expect(button).toHaveAttribute('aria-expanded', 'false')
  await userEvent.click(button)
  expect(screen.getAllByRole('row')).toHaveLength(1 + 60)

  await userEvent.click(screen.getByRole('button', { name: 'Show the first 25' }))
  expect(screen.getAllByRole('row')).toHaveLength(1 + 25)
})

test('has no button when every row already shows', () => {
  render(<LeaderboardTable rows={[graduate, reject]} />)
  expect(screen.queryByRole('button')).not.toBeInTheDocument()
})
