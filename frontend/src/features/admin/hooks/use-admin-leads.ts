import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import {
  fetchAdminLeads,
  patchConnectionLead,
  patchSpecialTariffLead,
  type LeadStatus,
} from '@/entities/admin'

import { adminQueryKeys } from '../lib/admin-query-keys'

export function useAdminLeads() {
  const queryClient = useQueryClient()

  const leads = useQuery({
    queryKey: adminQueryKeys.leads,
    queryFn: fetchAdminLeads,
  })

  const invalidate = () => queryClient.invalidateQueries({ queryKey: adminQueryKeys.leads })

  const patchConn = useMutation({
    mutationFn: ({ id, status }: { id: string; status: LeadStatus }) =>
      patchConnectionLead(id, status),
    onSuccess: invalidate,
  })

  const patchSpec = useMutation({
    mutationFn: ({ id, status }: { id: string; status: LeadStatus }) =>
      patchSpecialTariffLead(id, status),
    onSuccess: invalidate,
  })

  return { leads, patchConn, patchSpec }
}
