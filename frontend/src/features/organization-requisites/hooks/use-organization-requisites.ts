import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  fetchOrganization,
  orgQueryKeys,
  patchOrganization,
  type OrganizationDetails,
} from '@/entities/organization'
import { ApiError } from '@/shared/api/client'

export function useOrganizationRequisites(orgId: string) {
  const queryClient = useQueryClient()

  const organizationQuery = useQuery({
    queryKey: orgQueryKeys.detail(orgId),
    queryFn: () => fetchOrganization(orgId),
    enabled: Boolean(orgId),
  })

  const save = useMutation({
    mutationFn: (body: { name: string; details: OrganizationDetails }) =>
      patchOrganization(orgId, body),
    onSuccess: () => {
      toast.success('Реквизиты организации сохранены')
      void queryClient.invalidateQueries({ queryKey: orgQueryKeys.detail(orgId) })
      void queryClient.invalidateQueries({ queryKey: orgQueryKeys.list })
    },
    onError: (error: Error) => {
      toast.error(error instanceof ApiError ? error.message : error.message)
    },
  })

  return { organizationQuery, save }
}
