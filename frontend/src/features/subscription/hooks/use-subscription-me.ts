import { useQuery } from '@tanstack/react-query'

import { fetchSubscriptionMe, subscriptionQueryKeys } from '@/entities/subscription'

export { isSubscriptionBlocked, subscriptionStatusLabel } from '@/entities/subscription'

export function useSubscriptionMe() {
  return useQuery({
    queryKey: subscriptionQueryKeys.me,
    queryFn: fetchSubscriptionMe,
    staleTime: 120_000,
  })
}
