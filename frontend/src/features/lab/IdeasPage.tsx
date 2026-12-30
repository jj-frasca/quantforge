import { useState } from 'react'

import type { IdeaLedger, IdeaVerdict, LedgerIdea } from '../../types/lab'
import { useIdeaLedger } from './useIdeaLedger'

const REPO_DOCS = 'https://github.com/jj-frasca/quantforge/blob/master/docs'

const VERDICT_LABELS: Record<IdeaVerdict, string> = {
  rejected: 'Rejected',
  supported: 'Supported, not a lead',
  lead: 'Lead',
  waiting: 'Waiting for a test',
  disputed: 'Disputed',
  quarantined: 'Quarantined',
}

const VERDICTS = Object.keys(VERDICT_LABELS) as IdeaVerdict[]

const formatP = (value: number | null): string => {
  if (value === null) return '—'
  return value < 0.0001 ? '<0.0001' : value.toFixed(4)
}

export function IdeasPage() {
  const ledger = useIdeaLedger()

  return (
    <section aria-label="ideas page" className="page lab-dashboard">
      <header>
        <h2>Ideas tested</h2>
        <p>
          Every investment idea whose rule was fixed before its test, with what happened to it.
          Failures stay on the list.
        </p>
      </header>
      {ledger.isPending && <p role="status">Loading ideas…</p>}
      {ledger.isError && (
        <p role="alert">Could not load the ideas: {(ledger.error as Error).message}</p>
      )}
      {ledger.data &&
        (ledger.data.ideas === 0 ? (
          <p>No ideas have been recorded yet.</p>
        ) : (
          <LedgerView ledger={ledger.data} />
        ))}
    </section>
  )
}

function LedgerView({ ledger }: { ledger: IdeaLedger }) {
  const [filter, setFilter] = useState<IdeaVerdict | 'all'>('all')

  const all = ledger.batches.flatMap((batch) => batch.ideas)
  const count = (verdict: IdeaVerdict) => all.filter((idea) => idea.verdict === verdict).length
  const batches = ledger.batches
    .map((batch) => ({
      ...batch,
      shown: batch.ideas.filter((idea) => filter === 'all' || idea.verdict === filter),
    }))
    .filter((batch) => batch.shown.length > 0)

  return (
    <>
      <p className="summary">
        <strong>
          {ledger.ideas} ideas, {ledger.settings} versions tested, {count('lead')} leads.
        </strong>
      </p>
      <p className="section-lede">
        A supported idea passed the test that was set for it. With this many ideas, some are likely to pass by
        luck. A lead must also pass a stricter limit that counts every idea tried. Most supported ideas have
        faded:{' '}
        <a
          href={`${REPO_DOCS}/findings/FINDING-605-what-the-supported-ideas-pay-now.md`}
          target="_blank"
          rel="noreferrer"
        >
          what they would pay now ↗
        </a>
        .
      </p>
      <label>
        Show{' '}
        <select
          value={filter}
          onChange={(event) => setFilter(event.target.value as IdeaVerdict | 'all')}
        >
          <option value="all">All ({ledger.ideas})</option>
          {VERDICTS.filter((verdict) => verdict === filter || count(verdict) > 0).map((verdict) => (
            <option key={verdict} value={verdict}>
              {VERDICT_LABELS[verdict]} ({count(verdict)})
            </option>
          ))}
        </select>
      </label>
      {batches.map((batch) => (
        <section key={batch.protocol} aria-label={batch.title} className="lab-section">
          <h3>{batch.title}</h3>
          <p className="section-lede">
            <a href={`${REPO_DOCS}/adr/${batch.protocol}.md`} target="_blank" rel="noreferrer">
              Plan written before the test ↗
            </a>
          </p>
          <IdeaTable ideas={batch.shown} />
        </section>
      ))}
    </>
  )
}

function IdeaTable({ ideas }: { ideas: LedgerIdea[] }) {
  return (
    <div className="table-scroll">
      <table className="lab-table">
        <thead>
          <tr>
            <th>Idea</th>
            <th>Why it might work</th>
            <th>Versions</th>
            <th>First p-value</th>
            <th>Later p-value</th>
            <th>Outcome</th>
          </tr>
        </thead>
        <tbody>
          {ideas.map((idea) => (
            <tr key={idea.name}>
              <td>{idea.name}</td>
              <td>{idea.reason}</td>
              <td>{idea.settings}</td>
              <td>{formatP(idea.screen_p)}</td>
              <td>{formatP(idea.later_p)}</td>
              <td>{idea.outcome}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
