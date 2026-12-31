import { timestampKey } from '../../lib/returnedTimestamps'
import type { CompareRow } from './useCompareBacktests'

interface Props {
  results: CompareRow[]
}

// A display threshold only. A spread cannot identify what caused it.
const WIDE_SPREAD = 0.5

const fmt = (value: number): string => value.toFixed(2)

export function CompareSpreadCallout({ results }: Props) {
  const successful = results.filter((row) => row.status === 'success')
  if (successful.length < 2) return null

  const histories = successful.map((row) => timestampKey(row.data.equity_curve))
  const sharpes = successful.map((row) => row.data.metrics.sharpe)
  const min = Math.min(...sharpes)
  const max = Math.max(...sharpes)
  const spread = max - min
  const isWide = spread >= WIDE_SPREAD

  return (
    <section
      role="region"
      aria-label="Sharpe spread"
      className={`compare-spread-callout${isWide ? ' wide' : ''}`}
    >
      <strong>Sharpe spread: {fmt(spread)}</strong>{' '}
      <span>
        ({fmt(min)} → {fmt(max)} across {sharpes.length} configs)
      </span>
      <p className="compare-spread-flag">
        {histories.includes(null)
          ? 'Some returned dates are missing or ambiguous. The histories may differ.'
          : new Set(histories).size > 1
            ? 'These configurations have different returned dates. Differences in the histories may affect the spread.'
            : 'These configurations have the same returned dates. Matching dates do not establish complete histories or identical prices.'}
      </p>
    </section>
  )
}
