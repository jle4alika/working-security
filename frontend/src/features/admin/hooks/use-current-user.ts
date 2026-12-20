import { useQuery } from '@tanstack/react-query'

import { fetchCurrentUser, userQueryKeys } from '@/entities/user'
import { getAccessToken } from '@/shared/api/client'

export function useCurrentUser() {
  return useQuery({
    queryKey: userQueryKeys.session,
    queryFn: fetchCurrentUser,
    enabled: Boolean(getAccessToken()),
    staleTime: 60_000,
  })
}