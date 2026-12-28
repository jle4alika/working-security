import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { fetchEmployees } from '@/entities/employee'
import {
  createPpeFromRisk,
  createPpeIssue,
  downloadPpeIssueExcel,
  downloadPpeIssueWord,
  fetchOverdueReplacements,
  fetchPpeIssues,
  patchPpeIssue,
  searchEtn,
} from '@/entities/ppe'
import { fetchRiskCards } from '@/entities/risk-assessment'
import { readableError } from '@/shared/lib/ru-labels'

type UsePpeArgs = {
  orgId: string
  etnQuery: string
  etnCode: string
  newTitle: string
}

export function usePpe({ orgId, etnQuery, etnCode, newTitle }: UsePpeArgs) {
  const queryClient = useQueryClient()

  const issuesQuery = useQuery({
    queryKey: ['ppe', orgId],
    queryFn: () => fetchPpeIssues(orgId),
    enabled: Boolean(orgId),
  })

  const overdueQuery = useQuery({
    queryKey: ['ppe-overdue', orgId],
    queryFn: () => fetchOverdueReplacements(orgId),
    enabled: Boolean(orgId),
  })

  const etnSearchQuery = useQuery({
    queryKey: ['ppe-etn', orgId, etnQuery],
    queryFn: () => searchEtn(orgId, etnQuery),
    enabled: Boolean(orgId) && etnQuery.trim().length >= 2,
  })

  const employeesQuery = useQuery({
    queryKey: ['employees', orgId, 'ppe'],
    queryFn: () => fetchEmployees(orgId),
    enabled: Boolean(orgId),
  })

  const riskCardsQuery = useQuery({
    queryKey: ['risk-assessment', orgId, 'ppe'],
    queryFn: () => fetchRiskCards(orgId),
    enabled: Boolean(orgId),
  })

  const createMutation = useMutation({
    mutationFn: () =>
      createPpeIssue(orgId, {
        title: newTitle.trim(),
        payload: etnCode.trim() ? { etn_profession_code: etnCode.trim() } : {},
      }),
    onSuccess: () => {
      toast.success('Запись о выдаче создана')
      void queryClient.invalidateQueries({ queryKey: ['ppe', orgId] })
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось создать запись о выдаче.')),
  })

  const fromRiskMutation = useMutation({
    mutationFn: (body: { riskCardId: string; employeeId: string; wearDays: number; sizeLabel: string }) =>
      createPpeFromRisk(orgId, body.riskCardId, {
        employee_id: body.employeeId,
        wear_days: body.wearDays,
        size_label: body.sizeLabel,
        issue_date: new Date().toISOString().slice(0, 10),
      }),
    onSuccess: () => {
      toast.success('Выдача создана по карте риска')
      void queryClient.invalidateQueries({ queryKey: ['ppe', orgId] })
      void queryClient.invalidateQueries({ queryKey: ['ppe-overdue', orgId] })
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось создать выдачу по карте риска.')),
  })

  const wordMutation = useMutation({
    mutationFn: (issueId: string) => downloadPpeIssueWord(orgId, issueId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (issueId: string) => downloadPpeIssueExcel(orgId, issueId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  const patchMutation = useMutation({
    mutationFn: (vars: {
      issueId: string
      title?: string
      status?: string
      wearDays?: number
      sizeLabel?: string
    }) =>
      patchPpeIssue(orgId, vars.issueId, {
        title: vars.title,
        status: vars.status,
        wear_days: vars.wearDays,
        size_label: vars.sizeLabel,
      }),
    onSuccess: () => {
      toast.success('Запись о выдаче обновлена')
      void queryClient.invalidateQueries({ queryKey: ['ppe', orgId] })
      void queryClient.invalidateQueries({ queryKey: ['ppe-overdue', orgId] })
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось сохранить изменения.')),
  })

  return {
    issuesQuery,
    overdueQuery,
    etnSearchQuery,
    employeesQuery,
    riskCardsQuery,
    createMutation,
    fromRiskMutation,
    wordMutation,
    excelMutation,
    patchMutation,
  }
}
