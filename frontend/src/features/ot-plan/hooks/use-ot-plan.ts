import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import type { BudgetTk225Comparison, PlanItemStatus } from '@/entities/ot-plan'
import {
  addPlanItem,
  collectPlanItems,
  compareBudgetTk225,
  createAnnualPlan,
  exportOtPlanExcel,
  exportOtPlanWord,
  fetchAnnualPlan,
  fetchBudgetLines,
  patchPlanItem,
  upsertBudgetLine,
} from '@/entities/ot-plan'
import { ApiError } from '@/shared/api/client'
import { downloadOrgFile } from '@/shared/api/file-download'
import { parseRubToKopecks } from '@/shared/lib/format-money'
import { moduleForbidden } from '@/shared/ui/module-request-state'

type UseOtPlanArgs = {
  orgId: string
  planYear: number
  planTitle: string
  newItemTitle: string
  setNewItemTitle: (value: string) => void
  budgetCategory: string
  budgetPlanned: string
  payrollInput: string
  setTkComparison: (value: BudgetTk225Comparison) => void
}

export function useOtPlan({
  orgId,
  planYear,
  planTitle,
  newItemTitle,
  setNewItemTitle,
  budgetCategory,
  budgetPlanned,
  payrollInput,
  setTkComparison,
}: UseOtPlanArgs) {
  const queryClient = useQueryClient()

  const planQuery = useQuery({
    queryKey: ['ot-plan', orgId, planYear],
    queryFn: () => fetchAnnualPlan(orgId, planYear),
    retry: (_, error) => !(error instanceof ApiError && (error.status === 404 || error.status === 403)),
  })

  const budgetQuery = useQuery({
    queryKey: ['ot-plan-budget', orgId, planYear],
    queryFn: () => fetchBudgetLines(orgId, planYear),
    enabled: Boolean(planQuery.data),
    retry: false,
  })

  const forbidden = moduleForbidden(planQuery.error)

  const invalidatePlan = () => {
    void queryClient.invalidateQueries({ queryKey: ['ot-plan', orgId, planYear] })
    void queryClient.invalidateQueries({ queryKey: ['ot-plan-budget', orgId, planYear] })
  }

  const createPlanMutation = useMutation({
    mutationFn: () => createAnnualPlan(orgId, { title: planTitle, plan_year: planYear }),
    onSuccess: () => {
      toast.success('Годовой план создан')
      invalidatePlan()
    },
    onError: (error) => toast.error(error instanceof ApiError ? error.message : 'Ошибка создания'),
  })

  const collectMutation = useMutation({
    mutationFn: () => collectPlanItems(orgId, planYear),
    onSuccess: (data) => {
      toast.success(`Собрано пунктов: ${data.collected}`)
      invalidatePlan()
    },
    onError: (error) => toast.error(error instanceof ApiError ? error.message : 'Ошибка сбора'),
  })

  const addItemMutation = useMutation({
    mutationFn: () => addPlanItem(orgId, planYear, { title: newItemTitle, source_type: 'manual' }),
    onSuccess: () => {
      toast.success('Пункт добавлен')
      setNewItemTitle('')
      invalidatePlan()
    },
    onError: (error) => toast.error(error instanceof ApiError ? error.message : 'Ошибка'),
  })

  const patchItemMutation = useMutation({
    mutationFn: ({ itemId, status }: { itemId: string; status: PlanItemStatus }) =>
      patchPlanItem(orgId, itemId, { item_status: status }),
    onSuccess: () => {
      toast.success('Статус обновлён')
      invalidatePlan()
    },
    onError: (error) => toast.error(error instanceof ApiError ? error.message : 'Ошибка'),
  })

  const budgetMutation = useMutation({
    mutationFn: () => {
      const kopecks = parseRubToKopecks(budgetPlanned)
      if (kopecks == null) throw new Error('Введите сумму плана в рублях')
      return upsertBudgetLine(orgId, planYear, {
        category: budgetCategory,
        planned_amount_kopecks: kopecks,
        actual_amount_kopecks: 0,
      })
    },
    onSuccess: () => {
      toast.success('Строка бюджета сохранена')
      void queryClient.invalidateQueries({ queryKey: ['ot-plan-budget', orgId, planYear] })
    },
    onError: (error) =>
      toast.error(error instanceof Error ? error.message : 'Ошибка сохранения бюджета'),
  })

  const compareMutation = useMutation({
    mutationFn: () => {
      const kopecks = parseRubToKopecks(payrollInput)
      if (kopecks == null) throw new Error('Введите ФОТ в рублях')
      return compareBudgetTk225(orgId, planYear, kopecks)
    },
    onSuccess: (data) => {
      setTkComparison(data)
      toast.success('Сравнение выполнено')
    },
    onError: (error) => toast.error(error instanceof Error ? error.message : 'Ошибка'),
  })

  const exportWordMutation = useMutation({
    mutationFn: () => exportOtPlanWord(orgId, planYear),
    onSuccess: async (file) => {
      await downloadOrgFile(file.download_path, `plan-${planYear}.docx`)
      toast.success('Word сохранён')
    },
    onError: (error) => toast.error(error instanceof Error ? error.message : 'Ошибка выгрузки'),
  })

  const exportExcelMutation = useMutation({
    mutationFn: () => exportOtPlanExcel(orgId, planYear),
    onSuccess: async (file) => {
      await downloadOrgFile(file.download_path, `plan-${planYear}.xlsx`)
      toast.success('Excel сохранён')
    },
    onError: (error) => toast.error(error instanceof Error ? error.message : 'Ошибка выгрузки'),
  })

  const planMissing = planQuery.error instanceof ApiError && planQuery.error.status === 404

  return {
    planQuery,
    budgetQuery,
    forbidden,
    planMissing,
    createPlanMutation,
    collectMutation,
    addItemMutation,
    patchItemMutation,
    budgetMutation,
    compareMutation,
    exportWordMutation,
    exportExcelMutation,
  }
}
