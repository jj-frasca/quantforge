import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { EquityPoint } from '../../types/lab'
import { fmtCompact } from './format'
import { OldFigures } from './OldFigures'
import { useEquityCurve } from './useEquityCurve'

const PAPER_START = 100_000

const fmtCurrency = (value: number): string =>
  `$${value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`

const fmtReturn = (value: number, unit = '%'): string => `${value >= 0 ? '+' : ''}${(value * 100).toFixed(2)}${unit}`

export function EquityCurvePanel() {
  const curve = useEquityCurve()

  return (
    <section aria-label="equity curve section" className="lab-section">
      <h3>Paper account equity</h3>
      <p className="section-lede">
        Broker snapshots show changes in account equity, including any external cash flows.
        SPY uses completed daily closes. The recorded spread subtracts SPY from the account change
        using the baseline in effect at the time.
      </p>
      {curve.isPending && <p role="status">Loading equity curve…</p>}
      {curve.isError && (
        <p role="alert">Could not load the equity curve — {(curve.error as Error).message}</p>
      )}
      {curve.data && <EquityCurveView points={curve.data} />}
    </section>
  )
}

function EquityCurveView({ points }: { points: EquityPoint[] }) {
  if (points.length === 0) {
    return (
      <div className="equity-curve empty">
        <p>No equity snapshots yet — the curve fills in as the paper broker runs.</p>
      </div>
    )
  }

  const latest = points[points.length - 1]
  const asOf = latest.timestamp.slice(0, 10)
  const firstEquity = points[0].equity
  const up = latest.return_since_start >= 0

  const data = points.map((p) => ({ date: p.timestamp.slice(0, 10), equity: p.equity }))

  return (
    <div className="equity-curve">
      <OldFigures what="These figures are" since={latest.timestamp} />
      <div className="equity-headline">
        <span className="equity-value">{fmtCurrency(latest.equity)}</span>
        <span className={`status-badge ${up ? 'pass' : 'muted'}`}>
          {fmtReturn(latest.return_since_start)} since $100k start
        </span>
      </div>
      <div className="equity-headline">
        {firstEquity > 0 && (
          <span>Equity since first snapshot {fmtReturn(latest.equity / firstEquity - 1)}</span>
        )}
        {latest.benchmark_return_since_start != null && (
          <span>SPY completed-close change {fmtReturn(latest.benchmark_return_since_start)}</span>
        )}
        {latest.alpha_since_start != null && (
          <span className={`status-badge ${latest.alpha_since_start >= 0 ? 'pass' : 'muted'}`}>
            Recorded spread {fmtReturn(latest.alpha_since_start, ' pp')}
          </span>
        )}
      </div>
      <p className="summary">
        as of {asOf} · cash {fmtCurrency(latest.cash)} · {latest.n_positions} open research-book{' '}
        {latest.n_positions === 1 ? 'entry' : 'entries'}
      </p>
      {data.length >= 2 ? (
        <ResponsiveContainer width="100%" height={240}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" minTickGap={32} />
            <YAxis domain={['auto', 'auto']} tickFormatter={fmtCompact} width={72} />
            <Tooltip
              formatter={(value) => (typeof value === 'number' ? fmtCurrency(value) : String(value))}
            />
            <ReferenceLine y={PAPER_START} stroke="#94a3b8" strokeDasharray="4 4" label="start" />
            <Line type="monotone" name="Equity" dataKey="equity" stroke="#22c55e" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      ) : (
        <p className="note">The curve renders once a second snapshot accrues.</p>
      )}
    </div>
  )
}
