import { render, screen } from '@testing-library/react'

import { TestedPeriod } from './TestedPeriod'

const curve = (...days: string[]) =>
  days.map((day) => ({ timestamp_utc: `${day}T00:00:00Z`, equity: 100_000 }))
const asked = (start: string, end: string) => ({
  start_date: `${start}T00:00:00Z`,
  end_date: `${end}T00:00:00Z`,
})

test('states the first and last day of the result', () => {
  render(<TestedPeriod curve={curve('2020-12-10', '2023-06-01', '2026-12-30')} />)
  expect(screen.getByText('Tested on prices from 2020-12-10 to 2026-12-30.')).toBeInTheDocument()
})

test.each([
  ['the prices start late', '2016-01-01', '2026-12-31'],
  ['the prices end early', '2020-12-10', '2027-01-05'],
])('says so when %s', (_, start, end) => {
  render(
    <TestedPeriod curve={curve('2020-12-10', '2026-12-30')} requested={asked(start, end)} />,
  )
  expect(screen.getByText(/shorter than the period you asked for/i)).toHaveTextContent(
    `${start} to ${end}`,
  )
})

test('a gap of up to five days is a weekend or holiday, as on the server', () => {
  render(
    <TestedPeriod
      curve={curve('2020-01-06', '2024-12-27')}
      requested={asked('2020-01-01', '2025-01-01')}
    />,
  )
  expect(screen.queryByText(/shorter than/i)).not.toBeInTheDocument()
})

test('shows nothing for an empty result', () => {
  const { container } = render(<TestedPeriod curve={[]} />)
  expect(container).toBeEmptyDOMElement()
})
