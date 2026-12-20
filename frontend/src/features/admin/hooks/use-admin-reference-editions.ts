import { useQuery } from '@tanstack/react-query'

import { fetchReferenceEditions } from '@/entities/admin'

import { adminQueryKeys } from '../lib/admin-query-keys'

export function useAdminReferenceEditions() {
  return useQuery({
    queryKey: adminQueryKeys.referenceEditions,
    queryFn: fetchReferenceEditions,
  })
}
