import { useMutation, useQuery, useQueryClient, type UseQueryOptions } from '@tanstack/react-query'

import {
  createEquipmentQr,
  createEquipmentUnit,
  downloadEquipmentUnitExcel,
  downloadEquipmentUnitWord,
  fetchEquipment,
  recordInspection,
} from '@/entities/equipment'
import { ROUTES } from '@/shared/config/routes'
import { ApiError } from '@/shared/api/client'
import { readableError } from '@/shared/lib/ru-labels'
import { toast } from 'sonner'

type UseEquipmentArgs = {
  orgId: string
  title: string
  inventory: string
  comment: string
  onCreated: () => void
  onQrReady: (url: string) => void
  onInspected: () => void
}

function equipmentQueryKey(orgId: string) {
  return ['equipment', orgId] as const
}

function isModuleForbiddenError(error: unknown): boolean {
  return error instanceof ApiError && error.status === 403
}

function moduleQueryRetry(failureCount: number, error: unknown): boolean {
  if (isModuleForbiddenError(error)) return false
  return failureCount < 2
}

function useModuleScopedQuery<T>(options: UseQueryOptions<T, Error>) {
  const query = useQuery({ retry: moduleQueryRetry, ...options })
  return { ...query, moduleForbidden: isModuleForbiddenError(query.error) }
}

export function useEquipment({
  orgId,
  title,
  inventory,
  comment,
  onCreated,
  onQrReady,
  onInspected,
}: UseEquipmentArgs) {
  const queryClient = useQueryClient()

  const equipmentQuery = useModuleScopedQuery({
    queryKey: equipmentQueryKey(orgId),
    queryFn: () => fetchEquipment(orgId),
  })

  const create = useMutation({
    mutationFn: () =>
      createEquipmentUnit(orgId, {
        title: title.trim(),
        status: 'active',
        payload: { inventory_number: inventory.trim() || undefined },
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: equipmentQueryKey(orgId) })
      onCreated()
    },
  })

  const qr = useMutation({
    mutationFn: (unitId: string) => createEquipmentQr(orgId, unitId),
    onSuccess: (data) => {
      onQrReady(`${window.location.origin}${ROUTES.publicEquipment(data.token)}`)
    },
  })

  const inspection = useMutation({
    mutationFn: (unitId: string) =>
      recordInspection(orgId, unitId, {
        operation: 'routine',
        result: 'ok',
        comment: comment.trim(),
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: equipmentQueryKey(orgId) })
      onInspected()
    },
  })

  const wordMutation = useMutation({
    mutationFn: (unitId: string) => downloadEquipmentUnitWord(orgId, unitId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (unitId: string) => downloadEquipmentUnitExcel(orgId, unitId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  return { equipmentQuery, create, qr, inspection, wordMutation, excelMutation }
}
