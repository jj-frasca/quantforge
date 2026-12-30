import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'

import { server } from '../../test/server'
import { renderWithClient } from '../../test/utils'
import { CompaniesPage } from './CompaniesPage'

const company = {
  symbol: 'AAA',
  name: 'Alpha',
  folder: 'AAA-2026-12-23',
  day: '2026-12-23',
  price: 1048.5,
  base: 0.141,
  corrected_base: 0.112,
  worst: -0.093,
  ceiling: 54,
  view: 'Watch closely',
  shortlisted: true,
  passes_corrected: true,
}
const second = {
  ...company,
  symbol: 'BBB',
  name: 'Beta',
  folder: 'BBB-2026-12-23',
  corrected_base: 0.04,
  passes_corrected: false,
}
const outside = {
  ...second,
  symbol: 'CCC',
  name: 'Gamma',
  folder: 'CCC-2026-12-24',
  base: -0.02,
  corrected_base: null,
  shortlisted: false,
}

const serve = (companies: object[]) =>
  server.use(
    http.get('/api/v1/companies', () =>
      HttpResponse.json({ total: companies.length, shortlisted: 2, passing_corrected: 1, companies }),
    ),
  )
const names = () => screen.getAllByRole('link', { name: /Alpha|Beta|Gamma/ }).map((a) => a.textContent)

test('starts with the shortlist, its warning, and the worst case beside the base case', async () => {
  serve([company, second, outside])
  renderWithClient(<CompaniesPage />)

  expect(await screen.findByText(/2 of 3 companies pass both tests/)).toBeInTheDocument()
  expect(screen.getByText(/not advice and not a list to buy/i)).toBeInTheDocument()
  expect(screen.getByText(/they probably lean hopeful/i)).toBeInTheDocument()
  expect(screen.getByText(/3-year Treasury note paid 4\.86 % a year/)).toBeInTheDocument()
  expect(names()).toEqual(['Alpha', 'Beta'])
  const row = screen.getByRole('link', { name: 'Alpha' }).closest('tr') as HTMLElement
  for (const text of ['+14.1 %', '+11.2 %', '−9.3 %', '$54.00', 'Watch closely', '2026-12-23']) {
    expect(within(row).getByText(text)).toBeInTheDocument()
  }
  expect(within(row).getByText(/\$1,048\.50/)).toBeInTheDocument()
  expect(screen.getByRole('link', { name: 'Alpha' })).toHaveAttribute(
    'href',
    'https://github.com/jj-frasca/quantforge/blob/master/docs/equity/AAA-2026-12-23/README.md',
  )
})

test('can show every company, or only those that pass with every fault', async () => {
  serve([company, second, outside])
  renderWithClient(<CompaniesPage />)
  const choice = await screen.findByRole('combobox')

  await userEvent.selectOptions(choice, 'all')
  expect(names()).toEqual(['Alpha', 'Beta', 'Gamma'])
  expect(screen.getByText('not known')).toBeInTheDocument()

  await userEvent.selectOptions(choice, 'corrected')
  expect(names()).toEqual(['Alpha'])
})

test('searches all companies by name or symbol, also outside the shortlist', async () => {
  serve([company, second, outside])
  renderWithClient(<CompaniesPage />)
  const search = await screen.findByRole('searchbox')

  await userEvent.type(search, 'gam')
  expect(names()).toEqual(['Gamma'])
  expect(screen.getByRole('combobox')).toBeDisabled()
  await userEvent.clear(search)
  await userEvent.type(search, 'bbb')
  expect(names()).toEqual(['Beta'])
  await userEvent.clear(search)
  await userEvent.type(search, 'zzz')
  expect(screen.getByText('No company matches “zzz”.')).toBeInTheDocument()
})

test('keeps a long list short until the reader asks for all of it', async () => {
  serve(Array.from({ length: 60 }, (_, i) => ({ ...company, folder: `AAA-${i}`, name: `Alpha ${i}` })))
  renderWithClient(<CompaniesPage />)

  await userEvent.click(await screen.findByRole('button', { name: 'Show all 60' }))
  expect(names()).toHaveLength(60)
  await userEvent.click(screen.getByRole('button', { name: 'Show the first 50' }))
  expect(names()).toHaveLength(50)
})

test('says when there are no pages yet', async () => {
  serve([])
  renderWithClient(<CompaniesPage />)
  expect(await screen.findByText(/no company pages have been published yet/i)).toBeInTheDocument()
})

test('shows an error when the request fails', async () => {
  server.use(http.get('/api/v1/companies', () => new HttpResponse(null, { status: 500 })))
  renderWithClient(<CompaniesPage />)
  expect(await screen.findByRole('alert')).toHaveTextContent(/could not load the companies/i)
})
