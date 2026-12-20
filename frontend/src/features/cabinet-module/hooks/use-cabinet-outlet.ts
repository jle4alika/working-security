import { useOutletContext } from 'react-router-dom'

import type { SubscriptionMe } from '@/entities/subscription'

export type CabinetOutletContext = {
  subscription?: SubscriptionMe
  orgId: string
}

export function useCabinetOutlet(): CabinetOutletContext {
  return useOutletContext<CabinetOutletContext>()
}