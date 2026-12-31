// The API reports UTC. Compare ordered instants without losing sub-millisecond
// differences to Date.parse, or letting it silently roll an invalid date forward.
const utc = /^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?(?:Z|\+00:00)$/

export function timestampKey(points: { timestamp_utc: string }[]): string | null {
  if (points.length < 2) return null
  const times: string[] = []
  for (const { timestamp_utc } of points) {
    const match = utc.exec(timestamp_utc)
    if (!match) return null
    const [, second, fraction = ''] = match
    const time = Date.parse(second + 'Z')
    if (!Number.isFinite(time) || new Date(time).toISOString().slice(0, 19) !== second) return null
    const instant = second + '.' + fraction.padEnd(9, '0')
    if (times.length && times[times.length - 1] >= instant) return null
    times.push(instant)
  }
  return times.join(',')
}
