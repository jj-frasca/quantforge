import { useState } from 'react'

import type { PaperPosition } from '../../types/lab'
import { PositionEquityCurve } from './PositionEquityCurve'

function Curves({ positions }: { positions: PaperPosition[] }) {
  return (
    <div className="equity-curves">
      {positions.map((position) => (
        <PositionEquityCurve
          key={`${position.symbol}-${position.strategy_name}`}
          position={position}
        />
      ))}
    </div>
  )
}

// The table and the comparison chart above always count closed positions; only their curves wait.
export function PositionCurves({ positions }: { positions: PaperPosition[] }) {
  const [showClosed, setShowClosed] = useState(false)
  const closed = positions.filter((p) => p.status === 'closed')

  return (
    <>
      <Curves positions={positions.filter((p) => p.status !== 'closed')} />
      {closed.length > 0 && (
        <button
          type="button"
          className="show-more"
          aria-expanded={showClosed}
          onClick={() => setShowClosed(!showClosed)}
        >
          {showClosed ? 'Hide' : 'Show'} the curves of {closed.length} closed position
          {closed.length === 1 ? '' : 's'}
        </button>
      )}
      {showClosed && <Curves positions={closed} />}
    </>
  )
}
