import type { BillingPeriod, PublicBillingResponse } from '@/entities/public-billing/model/types'
import { apiRequest } from '@/shared/api/client'

export function fetchPublicBilling(period: BillingPeriod): Promise<PublicBillingResponse> {
  const query = new URLSearchParams({ period })
  return apiRequest<PublicBillingResponse>(`/public/billing?${query.toString()}`, {
    skipAuth: true,
  })
}