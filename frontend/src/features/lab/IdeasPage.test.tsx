import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { delay, http, HttpResponse } from 'msw'

import { server } from '../../test/server'
import { renderWithClient } from '../../test/utils'
import { IdeasPage } from './IdeasPage'

const idea = {
  reason: 'A reason.',
  settings: 1,
  screen_p: 0.2586,
  later_p: null,
  outcome: 'Rejected',
  verdict: 'rejected',
}

const ledger = {
  ideas: 3,
  settings: 4,
  batches: [
    {
      title: 'Calendar',
      protocol: 'ADR-502-calendar-batch',
      ideas: [
        { ...idea, name: 'quarter end', settings: 2 },
        {
          ...idea,
          name: 'odd lots',
          screen_p: 0.000008,
          outcome: 'Supported, not yet a lead',
          verdict: 'supported',
        },
      ],
    },
    {
      title: 'Split-offs',
      protocol: 'ADR-581-split-offs',
      ideas: [
        { ...idea, name: 'split offs', screen_p: null, outcome: 'Disputed', verdict: 'disputed' },
      ],
    },
  ],
}

test('shows the totals, each idea and a link to its plan', async () => {
  server.use(http.get('/api/v1/idea-ledger', () => HttpResponse.json(ledger)))
  renderWithClient(<IdeasPage />)

  expect(await screen.findByText('3 ideas, 4 versions tested, 0 leads.')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /what they would pay now/ })).toHaveAttribute(
    'href',
    expect.stringContaining('FINDING-605'),
  )
  const calendar = screen.getByRole('region', { name: 'Calendar' })
  expect(within(calendar).getByRole('cell', { name: '0.2586' })).toBeInTheDocument()
  expect(within(calendar).getByRole('cell', { name: '<0.0001' })).toBeInTheDocument()
  expect(within(calendar).getByRole('link')).toHaveAttribute(
    'href',
    'https://github.com/jj-frasca/quantforge/blob/master/docs/adr/ADR-502-calendar-batch.md',
  )
})

test('a withheld p-value is a dash, not a number', async () => {
  server.use(http.get('/api/v1/idea-ledger', () => HttpResponse.json(ledger)))
  renderWithClient(<IdeasPage />)

  const row = (await screen.findByRole('cell', { name: 'split offs' })).closest('tr')!
  expect(within(row).getAllByRole('cell', { name: '—' })).toHaveLength(2)
})

test('the filter hides other ideas and batches left empty', async () => {
  server.use(http.get('/api/v1/idea-ledger', () => HttpResponse.json(ledger)))
  renderWithClient(<IdeasPage />)

  await userEvent.selectOptions(await screen.findByRole('combobox'), 'supported')
  expect(screen.getByRole('cell', { name: 'odd lots' })).toBeInTheDocument()
  expect(screen.queryByRole('cell', { name: 'quarter end' })).not.toBeInTheDocument()
  expect(screen.queryByRole('region', { name: 'Split-offs' })).not.toBeInTheDocument()
  // The totals describe the whole ledger, whatever is shown.
  expect(screen.getByText('3 ideas, 4 versions tested, 0 leads.')).toBeInTheDocument()
})

test('an empty ledger says so', async () => {
  renderWithClient(<IdeasPage />)
  expect(await screen.findByText(/no ideas have been recorded/i)).toBeInTheDocument()
})

test('a failed request is shown as an error', async () => {
  server.use(http.get('/api/v1/idea-ledger', () => new HttpResponse(null, { status: 500 })))
  renderWithClient(<IdeasPage />)
  expect(await screen.findByRole('alert')).toHaveTextContent('Idea ledger request failed (500)')
})

// A slow request holds one of the browser's few connections, so the next page must not wait for it.
test('leaving the page stops its request', async () => {
  let stopped = false
  server.use(
    http.get('/api/v1/idea-ledger', async ({ request }) => {
      request.signal.addEventListener('abort', () => (stopped = true))
      await delay('infinite')
    }),
  )
  const { unmount } = renderWithClient(<IdeasPage />)
  await screen.findByRole('status')
  await delay(50)
  unmount()
  await waitFor(() => expect(stopped).toBe(true))
})
