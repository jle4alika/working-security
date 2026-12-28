import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  completeIncidentStage,
  createIncident,
  downloadIncidentExcel,
  downloadIncidentWord,
  fetchIncidentAttachments,
  uploadIncidentAttachment,
  extendIncidentInvestigation,
  fetchIncidentStages,
  fetchIncidents,
  fetchIncidentsAnalytics,
  patchIncident,
  type IncidentCase,
} from '@/entities/incident'
import { readableError } from '@/shared/lib/ru-labels'

type UseIncidentsArgs = {
  orgId: string
  newTitle: string
  caseKind: string
  severity: string
  incidentDate: string
  selected: IncidentCase | null
  onCreated: (row: IncidentCase) => void
  onDetailRefreshed: (row: IncidentCase) => void
}

export function useIncidents({
  orgId,
  newTitle,
  caseKind,
  severity,
  incidentDate,
  selected,
  onCreated,
  onDetailRefreshed,
}: UseIncidentsArgs) {
  const queryClient = useQueryClient()

  const listQuery = useQuery({
    queryKey: ['incidents', orgId],
    queryFn: () => fetchIncidents(orgId),
    enabled: Boolean(orgId),
  })

  const analyticsQuery = useQuery({
    queryKey: ['incidents-analytics', orgId],
    queryFn: () => fetchIncidentsAnalytics(orgId),
    enabled: Boolean(orgId),
  })

  const stagesQuery = useQuery({
    queryKey: ['incident-stages', orgId, selected?.id],
    queryFn: () => fetchIncidentStages(orgId, selected!.id),
    enabled: Boolean(orgId && selected?.id),
  })

  const attachmentsQuery = useQuery({
    queryKey: ['incident-attachments', orgId, selected?.id],
    queryFn: () => fetchIncidentAttachments(orgId, selected!.id),
    enabled: Boolean(orgId && selected?.id),
  })

  const createMutation = useMutation({
    mutationFn: () =>
      createIncident(orgId, {
        title: newTitle.trim(),
        case_kind: caseKind,
        severity,
        incident_date: incidentDate || new Date().toISOString().slice(0, 10),
      }),
    onSuccess: (row) => {
      toast.success('Случай зарегистрирован, этапы созданы')
      onCreated(row)
      void queryClient.invalidateQueries({ queryKey: ['incidents', orgId] })
      void queryClient.invalidateQueries({ queryKey: ['incidents-analytics', orgId] })
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось зарегистрировать случай.')),
  })

  const completeStageMutation = useMutation({
    mutationFn: (stageId: string) => completeIncidentStage(orgId, selected!.id, stageId),
    onSuccess: () => {
      toast.success('Этап отмечен выполненным')
      void queryClient.invalidateQueries({ queryKey: ['incident-stages', orgId, selected?.id] })
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось завершить этап.')),
  })

  const extendMutation = useMutation({
    mutationFn: (caseId: string) => extendIncidentInvestigation(orgId, caseId),
    onSuccess: (row) => {
      toast.success('Срок расследования продлён')
      onDetailRefreshed(row)
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось продлить расследование.')),
  })

  const refreshDetailMutation = useMutation({
    mutationFn: (caseId: string) => patchIncident(orgId, caseId, {}),
    onSuccess: (row) => onDetailRefreshed(row),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось обновить карточку случая.')),
  })

  const wordMutation = useMutation({
    mutationFn: (caseId: string) => downloadIncidentWord(orgId, caseId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (caseId: string) => downloadIncidentExcel(orgId, caseId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  const attachmentMutation = useMutation({
    mutationFn: (vars: { caseId: string; file: File; caption: string }) =>
      uploadIncidentAttachment(orgId, vars.caseId, vars.file, vars.caption),
    onSuccess: () => {
      toast.success('Файл прикреплён к случаю')
      void queryClient.invalidateQueries({
        queryKey: ['incident-attachments', orgId, selected?.id],
      })
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось прикрепить файл.')),
  })

  return {
    listQuery,
    analyticsQuery,
    stagesQuery,
    attachmentsQuery,
    createMutation,
    completeStageMutation,
    extendMutation,
    refreshDetailMutation,
    wordMutation,
    excelMutation,
    attachmentMutation,
  }
}
