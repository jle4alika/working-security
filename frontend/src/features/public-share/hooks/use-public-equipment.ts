import { useQuery } from '@tanstack/react-query'

import { fetchPublicEquipment } from '@/entities/equipment'
import { ApiError } from '@/shared/api/client'

export function usePublicEquipment(token: string | undefined) {
  return useQuery({
    queryKey: ['public-equipment', token],
    queryFn: () => fetchPublicEquipment(token!),
    enabled: Boolean(token),
    retry: (_, error) => !(error instanceof ApiError && (error.status === 404 || error.status === 403)),
  })
}
