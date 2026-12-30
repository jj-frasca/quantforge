import { useQuery } from '@tanstack/react-query'

import { requestIdeaLedger } from '../../services/lab'

export function useIdeaLedger() {
  return useQuery({ queryKey: ['idea-ledger'], queryFn: ({ signal }) => requestIdeaLedger(signal) })
}
