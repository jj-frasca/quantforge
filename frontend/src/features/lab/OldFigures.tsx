import { useState } from 'react'

const DAY = 24 * 60 * 60 * 1000
// After a Monday holiday, Friday's score stands until Wednesday morning, five days later.
const OLD_AFTER_DAYS = 6

export function OldFigures({ what, since }: { what: string; since: string }) {
  const [now] = useState(() => Date.now())
  const age = Math.floor((now - Date.parse(since)) / DAY)
  if (age < OLD_AFTER_DAYS) return null
  return (
    <p className="note">
      <strong>
        {what} {age} days old.
      </strong>{' '}
      They were last updated on {since.slice(0, 10)}.
    </p>
  )
}
