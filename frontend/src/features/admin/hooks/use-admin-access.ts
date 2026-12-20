import { useQuery } from '@tanstack/react-query'

import { fetchAdminLeads } from '@/entities/admin'
import { ApiError } from '@/shared/api/client'

import { adminQueryKeys } from '../lib/admin-query-keys'

export function useAdminAccessProbe() {
  return useQuery({
    queryKey: adminQueryKeys.leads,
    queryFn: fetchAdminLeads,
    retry: (failureCount, error) => {
      if (error instanceof ApiError && error.status === 403) return false
      return failureCount < 1
    },
  })
}
