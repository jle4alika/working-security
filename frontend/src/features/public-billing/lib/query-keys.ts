import type { BillingPeriod } from '@/entities/public-billing'

export const publicBillingQueryKeys = {
  all: ['public-billing'] as const,
  period: (period: BillingPeriod) => [...publicBillingQueryKeys.all, period] as const,
}