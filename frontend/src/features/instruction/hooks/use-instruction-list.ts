import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { createInstruction, fetchInstructions } from '@/entities/instruction'

type UseInstructionListArgs = {
  orgId: string
  title: string
  onCreated: () => void
}

const listKey = (orgId: string) => ['instructions', 'list', orgId] as const

export function useInstructionList({ orgId, title, onCreated }: UseInstructionListArgs) {
  const queryClient = useQueryClient()

  const listQuery = useQuery({
    queryKey: listKey(orgId),
    queryFn: () => fetchInstructions(orgId),
    enabled: Boolean(orgId),
  })

  const create = useMutation({
    mutationFn: () =>
      createInstruction(orgId, {
        title: title.trim(),
        status: 'active',
        payload: { profession: '' },
      }),
    onSuccess: () => {
      toast.success('Инструкция создана')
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
