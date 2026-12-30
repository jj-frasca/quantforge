import { useQuery } from '@tanstack/react-query'

import { requestCompanies } from '../../services/lab'

export function useCompanies() {
  return useQuery({ queryKey: ['companies'], queryFn: ({ signal }) => requestCompanies(signal) })
}
