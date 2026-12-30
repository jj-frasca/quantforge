import { useQuery } from '@tanstack/react-query'

import { requestCrossSectional } from '../../services/lab'

// The latest cross-sectional hunt (ADR-024, stored as ADR-473 describes) — advances weekly via
// the scheduled cloud hunt. Null until a hunt has produced a record.
export function useCrossSectional() {
  return useQuery({
    queryKey: ['cross-sectional'],
    queryFn: ({ signal }) => requestCrossSectional(signal),
  })
}
