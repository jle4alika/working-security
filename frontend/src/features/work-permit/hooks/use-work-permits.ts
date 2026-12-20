import { useMemo, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { fetchEmployees } from '@/entities/employee'
import {
  addPermitParticipant,
  closePermit,
  createWorkPermit,
  dailyCheckPermit,
  downloadPermitExcel,
  downloadPermitWord,
  extendPermit,
  fetchPermitValidation,
  fetchWorkPermits,
  issuePermit,
  voidPermit,
  type WorkPermit,
} from '@/entities/work-permit'
import { readableError } from '@/shared/lib/ru-labels'

type UseWorkPermitsArgs = {
  orgId: string
  selectedId: string | null
  title: string
  templateKind: string
  onCreated: (row: WorkPermit) => void
}

export function useWorkPermits({
  orgId,
  selectedId,
  title,
  templateKind,
  onCreated,
}: UseWorkPermitsArgs) {
  const queryClient = useQueryClient()
  const [knownPermits, setKnownPermits] = useState<Record<string, WorkPermit>>({})

  const remember = (row: WorkPermit) => {
    setKnownPermits((current) => ({
      ...current,
      [row.id]: { ...current[row.id], ...row },
    }))
  }

  const listQuery = useQuery({
    queryKey: ['work-permits', orgId],
    queryFn: () => fetchWorkPermits(orgId),
    enabled: Boolean(orgId),
  })

  const permits = useMemo(
    () =>
      (listQuery.data ?? []).map((row) => {
        const known = knownPermits[row.id]
        return known ? { ...row, ...known } : row
      }),
    [knownPermits, listQuery.data],
  )

  const selected = permits.find((row) => row.id === selectedId)

  const employeesQuery = useQuery({
    queryKey: ['employees', orgId, 'permits'],
    queryFn: () => fetchEmployees(orgId),
    enabled: Boolean(orgId && selectedId),
  })

  const validationQuery = useQuery({
    queryKey: ['permit-validation', orgId, selected?.id],
    queryFn: () => fetchPermitValidation(orgId, selected!.id),
    enabled: Boolean(orgId && selected?.id),
  })

  const invalidate = () => {
    void queryClient.invalidateQueries({ queryKey: ['work-permits', orgId] })
    if (selected?.id) {
      void queryClient.invalidateQueries({ queryKey: ['permit-validation', orgId, selected.id] })
    }
  }

  const createMutation = useMutation({
    mutationFn: () =>
      createWorkPermit(orgId, {
        title: title.trim(),
        template_kind: templateKind,
        valid_from: new Date().toISOString().slice(0, 10),
        valid_until: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10),
      }),
    onSuccess: (row: WorkPermit) => {
      remember(row)
      toast.success('Черновик наряда создан')
      onCreated(row)
      invalidate()
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось создать наряд.')),
  })

  const addParticipantMutation = useMutation({
    mutationFn: (body: {
      permitId: string
      employeeId: string
      role: string
      trainingOk: boolean
      medicalOk: boolean
      ppeOk: boolean
    }) =>
      addPermitParticipant(orgId, body.permitId, {
        employee_id: body.employeeId,
        role: body.role,
        training_ok: body.trainingOk,
        medical_ok: body.medicalOk,
        ppe_ok: body.ppeOk,
      }),
    onSuccess: () => {
      toast.success('Участник добавлен')
      invalidate()
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось добавить участника.')),
  })

  const issueMutation = useMutation({
    mutationFn: (permitId: string) => issuePermit(orgId, permitId),
    onSuccess: (row) => {
      remember(row)
      toast.success('Наряд выдан')
      invalidate()
    },
    onError: (error: Error) => toast.error(readableError(error, 'Не удалось выдать наряд.')),
  })

  const dailyMutation = useMutation({
    mutationFn: (permitId: string) => dailyCheckPermit(orgId, permitId),
    onSuccess: (row) => {
      remember(row)
      toast.success('Ежедневный допуск отмечен')
      invalidate()
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось отметить ежедневный допуск.')),
  })

  const extendPermitMutation = useMutation({
    mutationFn: (permitId: string) => extendPermit(orgId, permitId),
    onSuccess: (row) => {
      remember(row)
      toast.success('Наряд продлён')
      invalidate()
    },
    onError: (error: Error) => toast.error(readableError(error, 'Не удалось продлить наряд.')),
  })

  const closeMutation = useMutation({
    mutationFn: (permitId: string) => closePermit(orgId, permitId),
    onSuccess: (row) => {
      remember(row)
      toast.success('Наряд закрыт')
      invalidate()
    },
    onError: (error: Error) => toast.error(readableError(error, 'Не удалось закрыть наряд.')),
  })

  const voidMutation = useMutation({
    mutationFn: (permitId: string) => voidPermit(orgId, permitId),
    onSuccess: (row) => {
      remember(row)
      toast.success('Наряд аннулирован')
      invalidate()
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось аннулировать наряд.')),
  })

  const wordMutation = useMutation({
    mutationFn: (permitId: string) => downloadPermitWord(orgId, permitId),
    onSuccess: () => toast.success('Файл Word сохранён'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ наряда.')),
  })

  const excelMutation = useMutation({
    mutationFn: (permitId: string) => downloadPermitExcel(orgId, permitId),
    onSuccess: () => toast.success('Таблица Excel сохранена'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу наряда.')),
  })

  return {
    listQuery,
    permits,
    selected,
    employeesQuery,
    validationQuery,
    createMutation,
    addParticipantMutation,
    issueMutation,
    dailyMutation,
    extendPermitMutation,
    closeMutation,
    voidMutation,
    wordMutation,
    excelMutation,
  }
}
