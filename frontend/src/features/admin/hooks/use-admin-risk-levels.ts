import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { fetchRiskLevels, patchRiskLevels, type RiskLevelThreshold } from '@/entities/admin'
import { ApiError } from '@/shared/api/client'

import { adminQueryKeys } from '../lib/admin-query-keys'

export function useAdminRiskLevels(onForbidden: () => void) {
  const queryClient = useQueryClient()

  const query = useQuery({
    queryKey: adminQueryKeys.riskLevels,
    queryFn: fetchRiskLevels,
  })

  const save = useMutation({
    mutationFn: (levels: RiskLevelThreshold[]) => patchRiskLevels(levels),
    onSuccess: () => {
      toast.success('Границы уровней риска сохранены')
      void queryClient.invalidateQueries({ queryKey: adminQueryKeys.riskLevels })
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 403) {
        onForbidden()
        return
      }
      toast.error(error instanceof ApiError ? error.message : 'Не удалось сохранить границы')
    },
  })

  return { query, save }
}
