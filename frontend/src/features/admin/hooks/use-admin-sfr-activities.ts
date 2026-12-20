import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  createSfrActivity,
  deleteSfrActivity,
  fetchSfrActivities,
  patchSfrActivity,
  type SfrActivityPatch,
} from '@/entities/admin'
import { ApiError } from '@/shared/api/client'

import { adminQueryKeys } from '../lib/admin-query-keys'

type UseAdminSfrActivitiesArgs = {
  code: string
  title: string
  normRef: string
  onCreated: () => void
  onForbidden: () => void
}

export function useAdminSfrActivities({
  code,
  title,
  normRef,
  onCreated,
  onForbidden,
}: UseAdminSfrActivitiesArgs) {
  const queryClient = useQueryClient()

  const query = useQuery({
    queryKey: adminQueryKeys.sfrActivities,
    queryFn: fetchSfrActivities,
  })

  const create = useMutation({
    mutationFn: () =>
      createSfrActivity({
        code: code.trim(),
        title: title.trim(),
        norm_ref: normRef.trim(),
        is_active: true,
      }),
    onSuccess: () => {
      toast.success('Мероприятие добавлено')
      onCreated()
      void queryClient.invalidateQueries({ queryKey: adminQueryKeys.sfrActivities })
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 403) {
        onForbidden()
        return
      }
      toast.error(error instanceof ApiError ? error.message : 'Не удалось создать')
    },
  })

  const patch = useMutation({
    mutationFn: ({ id, body }: { id: string; body: SfrActivityPatch }) => patchSfrActivity(id, body),
    onSuccess: () => {
      toast.success('Мероприятие обновлено')
      void queryClient.invalidateQueries({ queryKey: adminQueryKeys.sfrActivities })
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 403) {
        onForbidden()
        return
      }
      toast.error(error instanceof ApiError ? error.message : 'Не удалось сохранить')
    },
  })

  const remove = useMutation({
    mutationFn: (id: string) => deleteSfrActivity(id),
    onSuccess: () => {
      toast.success('Мероприятие удалено')
      void queryClient.invalidateQueries({ queryKey: adminQueryKeys.sfrActivities })
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 403) {
        onForbidden()
        return
      }
      toast.error(error instanceof ApiError ? error.message : 'Не удалось удалить')
    },
  })

  return { query, create, patch, remove }
}
