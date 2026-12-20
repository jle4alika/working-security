import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { toast } from 'sonner'

import type { SfrCalculationMode, SfrCase } from '@/entities/sfr'
import {
  createSfrCase,
  exportSfrExcel,
  exportSfrWord,
  fetchSfrCalculation,
  listSfrCases,
  listSfrTransfers,
  patchSfrCase,
} from '@/entities/sfr'
import { ApiError } from '@/shared/api/client'
import { downloadOrgFile } from '@/shared/api/file-download'
import { parseRubToKopecks } from '@/shared/lib/format-money'

type UseSfrCaseArgs = {
  orgId: string
  selectedCaseId: string | null
  setSelectedCaseId: (id: string | null) => void
  newTitle: string
  fiscalYear: number
  calculationMode: SfrCalculationMode
  payrollRub: string
}

export function useSfrCase({
  orgId,
  selectedCaseId,
  setSelectedCaseId,
  newTitle,
  fiscalYear,
  calculationMode,
  payrollRub,
}: UseSfrCaseArgs) {
  const queryClient = useQueryClient()
  const [deadlines, setDeadlines] = useState<Record<string, string | null>>({})

  const rememberDeadline = (caseId: string, reportDeadline: string | null | undefined) => {
    if (!caseId) return
    setDeadlines((prev) => ({ ...prev, [caseId]: reportDeadline ?? null }))
  }

  const casesQuery = useQuery({
    queryKey: ['sfr', orgId, 'list'],
    queryFn: () => listSfrCases(orgId),
  })

  const activeCaseId = selectedCaseId ?? casesQuery.data?.[0]?.id ?? null

  const calculationQuery = useQuery({
    queryKey: ['sfr', orgId, activeCaseId, 'calculation'],
    queryFn: () => fetchSfrCalculation(orgId, activeCaseId!),
    enabled: Boolean(activeCaseId),
  })

  const transfersQuery = useQuery({
    queryKey: ['sfr', orgId, activeCaseId, 'transfers'],
    queryFn: () => listSfrTransfers(orgId, activeCaseId!),
    enabled: Boolean(activeCaseId),
  })

  const refreshCase = () => {
    void queryClient.invalidateQueries({ queryKey: ['sfr', orgId] })
  }

  const createMutation = useMutation({
    mutationFn: () => {
      const kopecks = parseRubToKopecks(payrollRub)
      if (kopecks == null) throw new Error('Укажите ФОТ в рублях')
      return createSfrCase(orgId, {
        title: newTitle,
        fiscal_year: fiscalYear,
        calculation_mode: calculationMode,
        payroll_fund_kopecks: kopecks,
      })
    },
    onSuccess: (created: SfrCase) => {
      toast.success('Кейс СФР создан')
      rememberDeadline(created.id, created.report_deadline)
      setSelectedCaseId(created.id)
      refreshCase()
    },
    onError: (error) => toast.error(error instanceof ApiError ? error.message : 'Ошибка'),
  })

  const patchMutation = useMutation({
    mutationFn: (body: Partial<{ calculation_mode: SfrCalculationMode; payroll_fund_kopecks: number }>) =>
      patchSfrCase(orgId, activeCaseId!, body),
    onSuccess: (updated) => {
      rememberDeadline(updated.id, updated.report_deadline)
      toast.success('Параметры обновлены')
      refreshCase()
    },
    onError: (error) => toast.error(error instanceof ApiError ? error.message : 'Ошибка'),
  })

  const exportWordMutation = useMutation({
    mutationFn: () => exportSfrWord(orgId, activeCaseId!),
    onSuccess: async (file) => {
      await downloadOrgFile(file.download_path, 'sfr-zayavlenie.docx')
      toast.success('Word сохранён')
    },
    onError: (error) => toast.error(error instanceof Error ? error.message : 'Ошибка'),
  })

  const exportExcelMutation = useMutation({
    mutationFn: () => exportSfrExcel(orgId, activeCaseId!),
    onSuccess: async (file) => {
      await downloadOrgFile(file.download_path, 'sfr-otchet.xlsx')
      toast.success('Excel сохранён')
    },
    onError: (error) => toast.error(error instanceof Error ? error.message : 'Ошибка'),
  })

  const selectedCase = casesQuery.data?.find((item) => item.id === activeCaseId)
  const summary = calculationQuery.data

  return {
    casesQuery,
    calculationQuery,
    transfersQuery,
    activeCaseId,
    selectedCase,
    reportDeadline: activeCaseId ? (deadlines[activeCaseId] ?? null) : null,
    summary,
    refreshCase,
    createMutation,
    patchMutation,
    exportWordMutation,
    exportExcelMutation,
  }
}
