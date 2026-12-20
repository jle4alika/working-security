import { useQuery } from '@tanstack/react-query'

import {
  fetchCockpitFeed,
  fetchCockpitRadar,
  fetchCockpitSummary,
} from '@/entities/cockpit'

export function useCockpitDashboard(orgId: string) {
  const summaryQuery = useQuery({
    queryKey: ['cockpit', 'summary'],
    queryFn: fetchCockpitSummary,
  })

  const radarQuery = useQuery({
    queryKey: ['cockpit', 'radar', orgId],
    queryFn: () => fetchCockpitRadar(orgId),
  })

  const feedQuery = useQuery({
    queryKey: ['cockpit', 'feed', orgId],
    queryFn: () => fetchCockpitFeed(orgId),
  })

  return { summaryQuery, radarQuery, feedQuery }
}
