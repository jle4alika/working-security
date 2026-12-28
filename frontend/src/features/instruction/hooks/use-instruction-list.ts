import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { createInstruction, fetchInstructions, type InstructionProject } from '@/entities/instruction'
import { readableError } from '@/shared/lib/ru-labels'

type UseInstructionListArgs = {
  orgId: string
  title: string
  onCreated: (project: InstructionProject) => void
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
        payload: { profession: title.trim() },
      }),
    onSuccess: (project) => {
      toast.success('Проект инструкции создан — заполните разделы ниже')
      onCreated(project)
      void queryClient.invalidateQueries({ queryKey: listKey(orgId) })
    },
    onError: (err: unknown) =>
      toast.error(readableError(err, 'Не удалось создать инструкцию.')),
  })

  return {
    data: listQuery.data,
    isLoading: listQuery.isLoading,
    isError: listQuery.isError,
    error: listQuery.error,
    create,
  }
}
