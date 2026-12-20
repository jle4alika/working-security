import { useQuery } from '@tanstack/react-query'

import { fetchPublicAuditReport } from '@/entities/audit'
import { auditQueryKeys } from '@/features/audit-inspection/model/query-keys'

export function usePublicAuditReport(token: string | undefined) {
  return useQuery({
    queryKey: auditQueryKeys.publicReport(token ?? ''),
    queryFn: () => fetchPublicAuditReport(token!),
    enabled: Boolean(token),
    retry: false,
  })
}
