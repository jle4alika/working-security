import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { createPrescription, fetchPrescriptions } from '@/entities/prescription'

type UsePrescriptionListArgs = {
  orgId: string
  title: string
  stage: string
  onCreated: () => void
}

const listKey = (orgId: string) => ['prescriptions', 'list', orgId] as const

export function usePrescriptionList({ orgId, title, stage, onCreated }: UsePrescriptionListArgs) {
  const queryClient = useQueryClient()

  const listQuery = useQuery({
    queryKey: listKey(orgId),
    queryFn: () => fetchPrescriptions(orgId),
    enabled: Boolean(orgId),
  })

  const create = useMutation({
    mutationFn: () =>
      createPrescription(orgId, {
        title: title.trim(),
        status: 'open',
        payload: { stage },
      }),
    onSuccess: () => {
      toast.success('Обход создан')
      onCreated()
      void queryClient.invalidateQueries({ queryKey: listKey(orgId) })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  return {
    data: listQuery.data,
    isLoading: listQuery.isLoading,
    isError: listQuery.isError,
    error: listQuery.error,
    create,
  }
}
