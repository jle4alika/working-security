import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { createAudit, fetchAudits } from '@/entities/audit'
import { auditQueryKeys } from '@/features/audit-inspection/model/query-keys'

export function useAuditList(orgId: string) {
  return useQuery({
    queryKey: auditQueryKeys.list(orgId),
    queryFn: () => fetchAudits(orgId),
    enabled: Boolean(orgId),
  })
}

export function useCreateAudit(orgId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (title: string) =>
      createAudit(orgId, {
        title: title.trim(),
        status: 'active',
        payload: { inspection_date: new Date().toISOString().slice(0, 10) },
      }),
    onSuccess: () => {
      toast.success('Проверка создана')
      void queryClient.invalidateQueries({ queryKey: auditQueryKeys.list(orgId) })
    },
    onError: (err: Error) => toast.error(err.message),
  })
}
