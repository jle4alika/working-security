import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { createDocumentPackRun, fetchDocumentPackRuns } from '@/entities/document-pack'

type UseDocumentPackListArgs = {
  orgId: string
  title: string
  onCreated: () => void
}

const listKey = (orgId: string) => ['document-pack', 'list', orgId] as const

export function useDocumentPackList({ orgId, title, onCreated }: UseDocumentPackListArgs) {
  const queryClient = useQueryClient()

  const listQuery = useQuery({
    queryKey: listKey(orgId),
    queryFn: () => fetchDocumentPackRuns(orgId),
    enabled: Boolean(orgId),
  })

  const create = useMutation({
    mutationFn: () =>
      createDocumentPackRun(orgId, {
        title: title.trim(),
        status: 'draft',
        payload: {},
      }),
    onSuccess: () => {
      toast.success('Запуск пакета создан')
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
