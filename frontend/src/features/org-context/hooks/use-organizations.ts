import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import {
  createOrganization,
  fetchOrganizations,
  orgQueryKeys,
  setActiveOrganization,
} from '@/entities/organization'

export function useOrganizations() {
  return useQuery({
    queryKey: orgQueryKeys.list,
    queryFn: fetchOrganizations,
    staleTime: 120_000,
  })
}

export function useSetActiveOrganization() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (organizationId: string) => setActiveOrganization(organizationId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: orgQueryKeys.active })
    },
  })
}

export function useCreateOrganization() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (name: string) => {
      const org = await createOrganization(name)
      await setActiveOrganization(org.id)
      return org
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: orgQueryKeys.list })
      void queryClient.invalidateQueries({ queryKey: orgQueryKeys.active })
    },
  })
}