// App: renders the shell + 7-page nav (Data Explorer / Backtest Results /
// Compare Configs / Validation / Live / Discoveries / About); default page is Data Explorer
// (natural flow: ingest first, then backtest or validate). Backend mocked with MSW.
//
// The 6 non-default pages are React.lazy()-loaded (perf: keeps the eager bundle small — see
// cb256e74), so a findByRole after a nav click waits on a dynamic import, not just a render.
// src/test/setup.ts sets the wait limit.
import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { beforeEach } from 'vitest'

import App from './App'
import { useAppShell } from './state/appShell'
import { server } from './test/server'
import { passingReport, renderWithClient } from './test/utils'

beforeEach(() => {
  // appShell is a Zustand singleton — reset between tests so each starts on the
  // default page with no pending handoff.
  useAppShell.setState({ activePage: 'data-explorer', pendingValidation: null })
})

test('renders the app shell with the Data Explorer page by default', () => {
  renderWithClient(<App />)
  expect(screen.getByRole('heading', { name: /quantforge/i })).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /ingest data/i })).toBeInTheDocument()
  expect(
    screen.getByRole('button', { name: 'Data Explorer', current: 'page' }),
  ).toBeInTheDocument()
})

test('switches to Validation and runs the suite', async () => {
  server.use(http.post('/api/v1/validate', () => HttpResponse.json(passingReport)))
  renderWithClient(<App />)
  await userEvent.click(screen.getByRole('button', { name: 'Validation' }))
  await userEvent.click(
    await screen.findByRole('button', { name: /run validation/i }),
  )
  expect(await screen.findByRole('status')).toHaveTextContent(/passes validation/i)
})

test('switches to Backtest Results from the nav', async () => {
  renderWithClient(<App />)
  await userEvent.click(screen.getByRole('button', { name: 'Backtest Results' }))
  expect(
    await screen.findByRole('button', { name: /run backtest/i }),
  ).toBeInTheDocument()
  expect(
    screen.getByRole('button', { name: 'Backtest Results', current: 'page' }),
  ).toBeInTheDocument()
})

test('switches to Compare Configs from the nav', async () => {
  renderWithClient(<App />)
  await userEvent.click(screen.getByRole('button', { name: 'Compare Configs' }))
  expect(
    await screen.findByRole('heading', { name: 'Compare Configurations' }),
  ).toBeInTheDocument()
  expect(
    screen.getByRole('button', { name: 'Compare Configs', current: 'page' }),
  ).toBeInTheDocument()
})

test('switches to the Live dashboard from the nav', async () => {
  renderWithClient(<App />)
  await userEvent.click(screen.getByRole('button', { name: 'Live' }))
  expect(
    await screen.findByRole('heading', { name: 'Live' }),
  ).toBeInTheDocument()
  expect(
    screen.getByRole('button', { name: 'Live', current: 'page' }),
  ).toBeInTheDocument()
})

test('switches to the Discoveries page from the nav', async () => {
  renderWithClient(<App />)
  await userEvent.click(screen.getByRole('button', { name: 'Discoveries' }))
  expect(
    await screen.findByRole('heading', { name: 'Discoveries' }),
  ).toBeInTheDocument()
  expect(
    screen.getByRole('button', { name: 'Discoveries', current: 'page' }),
  ).toBeInTheDocument()
  // The headline graduates panel is present.
  expect(screen.getByLabelText('graduates section')).toBeInTheDocument()
})

test('switches to the idea ledger from the nav', async () => {
  renderWithClient(<App />)
  await userEvent.click(screen.getByRole('button', { name: 'Ideas tested' }))
  expect(await screen.findByRole('heading', { name: 'Ideas tested' })).toBeInTheDocument()
})

test('switches to the company list from the nav', async () => {
  renderWithClient(<App />)
  await userEvent.click(screen.getByRole('button', { name: 'Companies' }))
  expect(await screen.findByRole('heading', { name: 'Companies' })).toBeInTheDocument()
})

test('switches to About and renders the static page', async () => {
  renderWithClient(<App />)
  await userEvent.click(screen.getByRole('button', { name: 'About' }))
  expect(
    await screen.findByRole('heading', { name: /about quantforge/i }),
  ).toBeInTheDocument()
})
