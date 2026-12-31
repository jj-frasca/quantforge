// ValidationReportPage: form renders once the catalog lands (async); submit sends the
// typed body the backend expects; success renders the report; failure surfaces the
// backend `detail`. Catalog comes from the test/server.ts default handler.
import { fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { beforeEach } from 'vitest'

import { useAppShell } from '../../state/appShell'
import { defaultStrategyCatalog, server } from '../../test/server'
import { passingReport, renderWithClient } from '../../test/utils'
import { ValidationReportPage } from './ValidationReportPage'

beforeEach(() => {
  // Reset appShell — Validation page consumes pendingValidation on mount.
  useAppShell.setState({ activePage: 'data-explorer', pendingValidation: null })
})

test('renders the form with sensible defaults once the catalog lands', async () => {
  renderWithClient(<ValidationReportPage />)
  expect(await screen.findByLabelText(/symbol/i)).toHaveValue('AAPL')
  expect(screen.getByLabelText(/^strategy$/i)).toHaveValue('sma')
  expect(screen.getByRole('button', { name: /run validation/i })).toBeEnabled()
})

test('submitting sends the typed body and renders the report on success', async () => {
  let body: unknown
  server.use(
    http.post('/api/v1/validate', async ({ request }) => {
      body = await request.json()
      return HttpResponse.json(passingReport)
    }),
  )

  renderWithClient(<ValidationReportPage />)
  // Wait for the catalog-driven dropdown to populate before selecting.
  await waitFor(() => {
    expect(screen.getByLabelText(/^strategy$/i)).not.toHaveValue('')
  })
  await userEvent.selectOptions(screen.getByLabelText(/^strategy$/i), 'momentum')
  await userEvent.click(screen.getByRole('button', { name: /run validation/i }))

  expect(await screen.findByRole('status')).toHaveTextContent(/passes validation/i)
  // Dates come from defaultDateRange(5) anchored to "today" — covered by
  // defaultDateRange.test.ts; here we just assert the rest of the body and the shape
  // of the date fields.
  expect(body).toMatchObject({
    symbol: 'AAPL',
    strategy: 'momentum',
  })
  const dateRe = /^\d{4}-\d{2}-\d{2}T00:00:00Z$/
  const wireBody = body as { start_date: string; end_date: string }
  expect(wireBody.start_date).toMatch(dateRe)
  expect(wireBody.end_date).toMatch(dateRe)
})

test('the catalog drives the strategy dropdown — new strategies appear automatically', async () => {
  // Regression for the bug where ValidationReportPage hardcoded the original three
  // names and silently dropped every new catalog entry. After ADR-010 §Consequences
  // extends /validate to the full catalog, every catalog option must be reachable.
  renderWithClient(<ValidationReportPage />)
  // Wait for options to populate (catalog is async).
  await waitFor(() => {
    const dropdown = screen.getByLabelText(/^strategy$/i)
    expect(dropdown.querySelectorAll('option').length).toBeGreaterThan(1)
  })
  const dropdown = screen.getByLabelText(/^strategy$/i)
  const optionValues = Array.from(dropdown.querySelectorAll('option')).map((o) => o.value)
  // The default test catalog (test/server.ts) includes mean_reversion among others.
  expect(optionValues).toContain('mean_reversion')
})

test('hydrates the form from a pending validation handoff on mount', async () => {
  // The methodology bridge from Compare Configs: clicking "Validate this config"
  // sets appShell.pendingValidation AND switches the page. ValidationReportPage
  // must consume that handoff on mount, pre-fill the form, and clear the store —
  // single-shot so re-navigating doesn't re-apply.
  useAppShell.setState({
    pendingValidation: {
      symbol: 'QQQ',
      strategy: 'mean_reversion',
      startDate: '2020-01-01',
      endDate: '2024-12-31',
    },
  })
  renderWithClient(<ValidationReportPage />)
  expect(await screen.findByLabelText(/symbol/i)).toHaveValue('QQQ')
  expect(screen.getByLabelText(/^strategy$/i)).toHaveValue('mean_reversion')
  expect(screen.getByLabelText(/start date/i)).toHaveValue('2020-01-01')
  expect(screen.getByLabelText(/end date/i)).toHaveValue('2024-12-31')
  // Store is cleared post-consumption so re-mounts don't re-apply.
  expect(useAppShell.getState().pendingValidation).toBeNull()
})

test('editing symbol and date fields propagates to the submitted request', async () => {
  let body: { symbol?: string; start_date?: string; end_date?: string } | undefined
  server.use(
    http.post('/api/v1/validate', async ({ request }) => {
      body = (await request.json()) as typeof body
      return HttpResponse.json(passingReport)
    }),
  )

  renderWithClient(<ValidationReportPage />)
  await screen.findByLabelText(/^strategy$/i)

  await userEvent.clear(screen.getByLabelText(/^symbol$/i))
  await userEvent.type(screen.getByLabelText(/^symbol$/i), 'qqq')
  const startInput = screen.getByLabelText(/start date/i)
  await userEvent.clear(startInput)
  await userEvent.type(startInput, '2018-04-10')
  const endInput = screen.getByLabelText(/end date/i)
  await userEvent.clear(endInput)
  await userEvent.type(endInput, '2023-11-30')

  await userEvent.click(screen.getByRole('button', { name: /run validation/i }))
  await screen.findByRole('status')

  expect(body?.symbol).toBe('QQQ')
  expect(body?.start_date).toBe('2018-04-10T00:00:00Z')
  expect(body?.end_date).toBe('2023-11-30T00:00:00Z')
})

test('shows the selected strategy citations when the catalog entry has them', async () => {
  server.use(
    http.get('/api/v1/strategies', () =>
      HttpResponse.json([
        { ...defaultStrategyCatalog[0], citations: ['Lo & MacKinlay (1990)', 'Moskowitz et al. (2012)'] },
        ...defaultStrategyCatalog.slice(1),
      ]),
    ),
  )
  renderWithClient(<ValidationReportPage />)
  expect(await screen.findByText('Lo & MacKinlay (1990)')).toBeInTheDocument()
  expect(screen.getByText('Moskowitz et al. (2012)')).toBeInTheDocument()
})

test('surfaces the backend detail when validation fails', async () => {
  server.use(
    http.post('/api/v1/validate', () =>
      HttpResponse.json({ detail: 'insufficient data' }, { status: 422 }),
    ),
  )
  renderWithClient(<ValidationReportPage />)
  await screen.findByLabelText(/^strategy$/i)
  await userEvent.click(screen.getByRole('button', { name: /run validation/i }))
  await waitFor(() => {
    expect(screen.getByRole('alert')).toHaveTextContent(/insufficient data/i)
  })
})

test('surfaces a catalog error when /strategies fails', async () => {
  server.use(http.get('/api/v1/strategies', () => HttpResponse.json({}, { status: 500 })))
  renderWithClient(<ValidationReportPage />)
  await waitFor(() => {
    expect(screen.getByRole('alert')).toHaveTextContent(/could not load the strategy catalog/i)
  })
  expect(screen.queryByLabelText(/^strategy$/i)).not.toBeInTheDocument()
})

test('disables submit and shows an inline message for an equal or reversed date range', async () => {
  // FINDING-064: the backend (ADR-133) now rejects equal/reversed ranges with a 422 —
  // this form should catch it before submit rather than round-trip to find out.
  renderWithClient(<ValidationReportPage />)
  const startInput = await screen.findByLabelText(/start date/i)
  const endInput = screen.getByLabelText(/end date/i)
  await userEvent.clear(startInput)
  await userEvent.type(startInput, '2021-01-01')
  await userEvent.clear(endInput)
  await userEvent.type(endInput, '2021-01-01')

  expect(screen.getByRole('alert')).toHaveTextContent(/start date must be before end date/i)
  expect(screen.getByRole('button', { name: /run validation/i })).toBeDisabled()

  await userEvent.clear(endInput)
  await userEvent.type(endInput, '2022-01-01')
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  expect(screen.getByRole('button', { name: /run validation/i })).not.toBeDisabled()
})

test('shows a "Validating…" label on the submit button while the request is in flight', async () => {
  let releaseResponse: () => void = () => {}
  const pending = new Promise<void>((resolve) => {
    releaseResponse = resolve
  })
  server.use(
    http.post('/api/v1/validate', async () => {
      await pending
      return HttpResponse.json(passingReport)
    }),
  )
  renderWithClient(<ValidationReportPage />)
  const button = await screen.findByRole('button', { name: /run validation/i })
  await userEvent.click(button)

  expect(await screen.findByRole('button', { name: /validating…/i })).toBeDisabled()

  releaseResponse()
  await waitFor(() => {
    expect(screen.getByRole('button', { name: /run validation/i })).toBeInTheDocument()
  })
})

test('says when the prices cover less than the period that was validated', async () => {
  server.use(
    http.post('/api/v1/validate', () =>
      HttpResponse.json({
        ...passingReport,
        first_bar_utc: '2020-12-10T00:00:00Z',
        last_bar_utc: '2023-12-29T00:00:00Z',
      }),
    ),
  )
  renderWithClient(<ValidationReportPage />)
  fireEvent.change(await screen.findByLabelText(/start date/i), { target: { value: '2016-01-01' } })
  fireEvent.change(screen.getByLabelText(/end date/i), { target: { value: '2024-01-01' } })
  await userEvent.click(screen.getByRole('button', { name: /run validation/i }))

  expect(await screen.findByText(/shorter than the period you asked for/i)).toHaveTextContent(
    '2016-01-01 to 2024-01-01',
  )
  expect(screen.getByText('Tested on prices from 2020-12-10 to 2023-12-29.')).toBeInTheDocument()
})

test.each([
  { first_bar_utc: undefined, last_bar_utc: undefined },
  { first_bar_utc: '2024-01-01T00:00:00Z', last_bar_utc: undefined },
  { first_bar_utc: null, last_bar_utc: '2024-01-02T00:00:00Z' },
  { first_bar_utc: '2024-02-30T00:00:00Z', last_bar_utc: '2024-03-01T00:00:00Z' },
  { first_bar_utc: '2024-01-02T00:00:00Z', last_bar_utc: '2024-01-01T00:00:00Z' },
])('preserves the report without inventing a range for %o', async (dates) => {
  server.use(http.post('/api/v1/validate', () => HttpResponse.json({ ...passingReport, ...dates })))
  renderWithClient(<ValidationReportPage />)
  await userEvent.click(await screen.findByRole('button', { name: /run validation/i }))
  const report = await screen.findByRole('region', { name: /^validation report$/i })
  expect(report).toHaveTextContent(/passes validation/i)
  expect(report).not.toHaveTextContent(/tested on prices|shorter than/i)
})
