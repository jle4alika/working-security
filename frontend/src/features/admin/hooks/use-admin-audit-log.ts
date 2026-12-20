import { useQuery } from '@tanstack/react-query'

import { fetchAdminAuditLog } from '@/entities/admin'

import { adminQueryKeys } from '../lib/admin-query-keys'

type UseAdminAuditLogArgs = {
  limit: number
  offset: number
  actorUserId: string
  actionFilter: string
}

export function useAdminAuditLog({ limit, offset, actorUserId, actionFilter }: UseAdminAuditLogArgs) {
  return useQuery({
    queryKey: adminQueryKeys.auditLog({
      limit,
      offset,
      actor_user_id: actorUserId || undefined,
      action: actionFilter || undefined,
    }),
    queryFn: () =>
      fetchAdminAuditLog({
        limit,
        offset,
        actor_user_id: actorUserId || undefined,
        action: actionFilter || undefined,
      }),
  })
}
