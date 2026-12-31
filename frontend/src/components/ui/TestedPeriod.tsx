import type { BacktestRequest } from '../../types/backtest'

// The same tolerance as _RANGE_COVERAGE_TOLERANCE in backend/app/api/v1/backtest.py.
const TOLERANCE_MS = 5 * 24 * 60 * 60 * 1000

const day = (iso: string): string => iso.slice(0, 10)

interface Props {
  curve: { timestamp_utc: string }[]
  requested?: Pick<BacktestRequest, 'start_date' | 'end_date'>
}

// A company listed inside the requested range is tested on fewer years than asked for.
export function TestedPeriod({ curve, requested }: Props) {
  const first = curve.at(0)?.timestamp_utc
  const last = curve.at(-1)?.timestamp_utc
  if (first === undefined || last === undefined) return null
  const shorter =
    requested !== undefined &&
    (Date.parse(first) - Date.parse(requested.start_date) > TOLERANCE_MS ||
      Date.parse(requested.end_date) - Date.parse(last) > TOLERANCE_MS)
  return (
    <>
      <p>
        Tested on prices from {day(first)} to {day(last)}.
      </p>
      {shorter && (
        <p role="note">
          <strong>
            This is shorter than the period you asked for ({day(requested.start_date)} to{' '}
            {day(requested.end_date)}).
          </strong>{' '}
          Every figure describes only the days tested.
        </p>
      )}
    </>
  )
}
