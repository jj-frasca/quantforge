import { useState } from 'react'

import type { Companies, Company } from '../../types/lab'
import { useCompanies } from './useCompanies'

const REPO_DOCS = 'https://github.com/jj-frasca/quantforge/blob/master/docs'
const FIRST = 50

type Choice = 'corrected' | 'shortlist' | 'all'

const percent = (value: number | null): string =>
  value === null ? 'not known' : `${value < 0 ? '−' : '+'}${Math.abs(value * 100).toFixed(1)} %`

const dollars = (value: number): string =>
  value.toLocaleString('en-US', { style: 'currency', currency: 'USD' })

export function CompaniesPage() {
  const companies = useCompanies()

  return (
    <section aria-label="companies page" className="page lab-dashboard">
      <header>
        <h2>Companies</h2>
        <p>
          What each company might return a year over three years, worked out from its own filings.
        </p>
      </header>
      {companies.isPending && <p role="status">Loading companies…</p>}
      {companies.isError && (
        <p role="alert">Could not load the companies: {(companies.error as Error).message}</p>
      )}
      {companies.data &&
        (companies.data.total === 0 ? (
          <p>No company pages have been published yet.</p>
        ) : (
          <CompanyList data={companies.data} />
        ))}
    </section>
  )
}

function CompanyList({ data }: { data: Companies }) {
  const [choice, setChoice] = useState<Choice>('shortlist')
  const [search, setSearch] = useState('')
  const [showAll, setShowAll] = useState(false)

  const wanted = search.trim().toLowerCase()
  const found = data.companies.filter((company) =>
    // A search looks at every company, so that a name outside the shortlist is not "missing".
    wanted
      ? company.name.toLowerCase().includes(wanted) || company.symbol.toLowerCase().includes(wanted)
      : choice === 'all' || (choice === 'shortlist' ? company.shortlisted : company.passes_corrected),
  )

  return (
    <>
      <p className="summary">
        <strong>
          {data.shortlisted} of {data.total} companies pass both tests of the shortlist.{' '}
          {data.passing_corrected} still pass with every recorded fault counted.
        </strong>
      </p>
      <p className="section-lede">
        This is not advice and not a list to buy. Each figure follows from my own assumptions, and
        they probably lean hopeful: about one in three similar companies with complete figures did as
        well as a typical base case (
        <a
          href={`${REPO_DOCS}/findings/FINDING-601-base-cases-without-bought-growth.md`}
          target="_blank"
          rel="noreferrer"
        >
          how I checked
        </a>
        ). Prices are those on each page&apos;s date, not today&apos;s.
      </p>
      <p className="section-lede">
        To be on the shortlist, the base case must return at least 10 % a year. The case that tests
        its weakest point must lose no more than 10 % a year.
      </p>
      <p className="section-lede">
        For comparison, a 3-year Treasury note paid 4.86 % a year on 29 December 2026, with no loss if
        held to the end. Similar companies did well enough to beat that in about 36 % of past cases
        with complete figures (
        <a
          href={`${REPO_DOCS}/findings/FINDING-604-a-treasury-note-is-hard-to-beat.md`}
          target="_blank"
          rel="noreferrer"
        >
          the comparison
        </a>
        ).
      </p>
      <div className="form-row">
        <label>
          Show{' '}
          <select
            value={choice}
            disabled={wanted !== ''}
            onChange={(event) => setChoice(event.target.value as Choice)}
          >
            <option value="shortlist">Shortlist ({data.shortlisted})</option>
            <option value="corrected">
              Still passing with every fault ({data.passing_corrected})
            </option>
            <option value="all">All ({data.total})</option>
          </select>
        </label>{' '}
        <label>
          Search all{' '}
          <input
            type="search"
            value={search}
            placeholder="Name or symbol"
            onChange={(event) => setSearch(event.target.value)}
          />
        </label>
      </div>
      {found.length === 0 ? (
        <p>No company matches “{search.trim()}”.</p>
      ) : (
        <CompanyTable companies={showAll ? found : found.slice(0, FIRST)} />
      )}
      {found.length > FIRST && (
        <button
          type="button"
          className="show-more"
          aria-expanded={showAll}
          onClick={() => setShowAll(!showAll)}
        >
          {showAll ? `Show the first ${FIRST}` : `Show all ${found.length}`}
        </button>
      )}
    </>
  )
}

function CompanyTable({ companies }: { companies: Company[] }) {
  return (
    <div className="table-scroll">
      <table className="lab-table">
        <thead>
          <tr>
            <th>Company</th>
            <th>Price then</th>
            <th>Base case, a year</th>
            <th>With every fault</th>
            <th>Worst case</th>
            <th>Price that earns 10 %</th>
            <th>View</th>
          </tr>
        </thead>
        <tbody>
          {companies.map((company) => (
            <tr key={company.folder}>
              <td>
                <a
                  href={`${REPO_DOCS}/equity/${company.folder}/README.md`}
                  target="_blank"
                  rel="noreferrer"
                >
                  {company.name}
                </a>{' '}
                ({company.symbol})
              </td>
              <td>
                {dollars(company.price)}
                <br />
                <small>{company.day}</small>
              </td>
              <td>{percent(company.base)}</td>
              <td>{percent(company.corrected_base)}</td>
              <td>{percent(company.worst)}</td>
              <td>{dollars(company.ceiling)}</td>
              <td>{company.view}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
