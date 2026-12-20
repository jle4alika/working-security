import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  createChecklistItem,
  deleteChecklistItem,
  fetchAdminChecklist,
  importChecklistFile,
  patchChecklistItem,
  type ChecklistCreateBody,
} from '@/entities/admin'
import { ApiError } from '@/shared/api/client'

import { adminQueryKeys } from '../lib/admin-query-keys'

type UseAdminChecklistArgs = {
  editionId: string
  industryBlock: string
}

export function useAdminChecklist({ editionId, industryBlock }: UseAdminChecklistArgs) {
  const queryClient = useQueryClient()
  const query = useQuery({
    queryKey: adminQueryKeys.checklist({
      edition_id: editionId || undefined,
      industry_block: industryBlock || undefined,
    }),
    queryFn: () =>
      fetchAdminChecklist({
        edition_id: editionId || undefined,
        industry_block: industryBlock || undefined,
      }),
  })

  const patchPenalties = useMutation({
    mutationFn: ({ id, penalties }: { id: string; penalties: Record<string, number> }) =>
      patchChecklistItem(id, { penalties }),
    onSuccess: () => {
      toast.success('Штрафы пункта сохранены')
      void queryClient.invalidateQueries({ queryKey: ['admin', 'checklist'] })
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 403) return
      toast.error(error instanceof ApiError ? error.message : 'Не удалось сохранить штрафы')
    },
  })

  const create = useMutation({
    mutationFn: (body: ChecklistCreateBody) => createChecklistItem(body),
    onSuccess: () => {
      toast.success('Пункт чек-листа добавлен')
      void queryClient.invalidateQueries({ queryKey: ['admin', 'checklist'] })
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 403) return
      toast.error(error instanceof ApiError ? error.message : 'Не удалось создать пункт')
    },
  })

  const remove = useMutation({
    mutationFn: (id: string) => deleteChecklistItem(id),
    onSuccess: () => {
      toast.success('Пункт чек-листа удалён')
      void queryClient.invalidateQueries({ queryKey: ['admin', 'checklist'] })
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 403) return
      toast.error(error instanceof ApiError ? error.message : 'Не удалось удалить пункт')
    },
  })

  const importFile = useMutation({
    mutationFn: ({ file, defaultEditionId }: { file: File; defaultEditionId?: string }) =>
      importChecklistFile(file, defaultEditionId),
    onSuccess: (result) => {
      toast.success(`Импортировано пунктов: ${result.imported_count}`)
      void queryClient.invalidateQueries({ queryKey: ['admin', 'checklist'] })
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 403) return
      toast.error(error instanceof ApiError ? error.message : 'Не удалось импортировать файл')
    },
  })

  return { ...query, patchPenalties, create, remove, importFile }
}
