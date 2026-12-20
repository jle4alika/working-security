import { useQuery } from '@tanstack/react-query'

import { fetchPublicCockpitSnapshot } from '@/entities/cockpit'

export function usePublicCockpitSnapshot(token: string | undefined) {
  return useQuery({
    queryKey: ['public-cockpit', token ?? ''],
    queryFn: () => fetchPublicCockpitSnapshot(token!),
    enabled: Boolean(token),
    retry: false,
  })
}
