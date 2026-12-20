import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  createRiskCard,
  downloadRiskCardExcel,
  downloadRiskCardWord,
  fetchRiskCards,
  fetchRiskScore,
  patchRiskCard,
  type RiskCard,
} from '@/entities/risk-assessment'
import { readableError, statusLabel } from '@/shared/lib/ru-labels'

type UseRiskCardsArgs = {
  orgId: string
  newTitle: string
  newPosition: string
  onCreated: (row: { id: string }) => void
}

export function useRiskCards({ orgId, newTitle, newPosition, onCreated }: UseRiskCardsArgs) {
  const queryClient = useQueryClient()

  const listQuery = useQuery({
    queryKey: ['risk-assessment', orgId],
    queryFn: () => fetchRiskCards(orgId),
    enabled: Boolean(orgId),
  })

  const createMutation = useMutation({
    mutationFn: () =>
      createRiskCard(orgId, {
        title: newTitle.trim(),
        payload: {
          position_title: newPosition.trim(),
          severity: 2,
          probability: 2,
          hazard_code: 'general',
        },
      }),
    onSuccess: (row) => {
      toast.success('Карта риска создана')
      onCreated(row)
      void queryClient.invalidateQueries({ queryKey: ['risk-assessment', orgId] })
    },
    onError: (error: Error) => toast.error(error.message),
  })

  const scoreMutation = useMutation({
    mutationFn: (cardId: string) => fetchRiskScore(orgId, cardId),
    onSuccess: (row) => {
      queryClient.setQueryData<RiskCard[]>(['risk-assessment', orgId], (prev) =>
        (prev ?? []).map((item) => (item.id === row.id ? row : item)),
      )
      toast.success(
        `Балл риска: ${row.risk_score ?? '—'} (${row.risk_level?.label || statusLabel(row.risk_level?.code)})`,
      )
    },
    onError: (error: Error) => toast.error(error.message),
  })

  const patchMutation = useMutation({
    mutationFn: ({ id, severity, probability }: { id: string; severity: number; probability: number }) =>
      patchRiskCard(orgId, id, { severity, probability }),
    onSuccess: () => {
      toast.success('Оценка обновлена')
      void queryClient.invalidateQueries({ queryKey: ['risk-assessment', orgId] })
    },
    onError: (error: Error) => toast.error(error.message),
  })

  const wordMutation = useMutation({
    mutationFn: (cardId: string) => downloadRiskCardWord(orgId, cardId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (cardId: string) => downloadRiskCardExcel(orgId, cardId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  return { listQuery, createMutation, scoreMutation, patchMutation, wordMutation, excelMutation }
}
