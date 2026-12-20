import { useQuery } from '@tanstack/react-query'

import { fetchPublicBilling, type BillingPeriod } from '@/entities/public-billing'
import { publicBillingQueryKeys } from '@/features/public-billing/lib/query-keys'

export function usePublicBilling(period: BillingPeriod) {
  return useQuery({
    queryKey: publicBillingQueryKeys.period(period),
    queryFn: () => fetchPublicBilling(period),
  })
}