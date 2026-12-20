import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  createViolation,
  fetchPrescription,
  fetchViolations,
  patchPrescription,
  patchViolation,
} from '@/entities/prescription'
import { requestAndDownloadDocument } from '@/shared/api/document-export-api'
import { orgApiPath } from '@/shared/api/org-path'

type UsePrescriptionDetailArgs = {
  orgId: string
  roundId: string | undefined
  department: string
  measure: string
  dueDate: string
  onViolationAdded: () => void
}

export function usePrescriptionDetail({
  orgId,
  roundId,
  department,
  measure,
  dueDate,
  onViolationAdded,
}: UsePrescriptionDetailArgs) {
  const queryClient = useQueryClient()
  const roundKey = ['prescriptions', 'detail', orgId, roundId] as const
  const violationsKey = ['prescriptions', 'violations', orgId, roundId] as const

  const roundQuery = useQuery({
    queryKey: roundKey,
    queryFn: () => fetchPrescription(orgId, roundId!),
    enabled: Boolean(orgId && roundId),
  })

  const violationsQuery = useQuery({
    queryKey: violationsKey,
    queryFn: () => fetchViolations(orgId, roundId!),
    enabled: Boolean(orgId && roundId),
  })

  const addViolation = useMutation({
    mutationFn: () =>
      createViolation(orgId, roundId!, {
        department_name: department,
        measure,
        due_date: dueDate || undefined,
      }),
    onSuccess: () => {
      toast.success('Нарушение добавлено')
      onViolationAdded()
      void queryClient.invalidateQueries({ queryKey: violationsKey })
      void queryClient.invalidateQueries({ queryKey: roundKey })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const remediate = useMutation({
    mutationFn: (violationId: string) =>
      patchViolation(orgId, roundId!, violationId, { remediated: true }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: violationsKey })
      void queryClient.invalidateQueries({ queryKey: roundKey })
      void queryClient.invalidateQueries({ queryKey: ['prescriptions', 'list', orgId] })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const closeRound = useMutation({
    mutationFn: () => patchPrescription(orgId, roundId!, { status: 'closed' }),
    onSuccess: () => {
      toast.success('Обход закрыт')
      void queryClient.invalidateQueries({ queryKey: roundKey })
      void queryClient.invalidateQueries({ queryKey: ['prescriptions', 'list', orgId] })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const word = useMutation({
    mutationFn: () =>
      requestAndDownloadDocument(
        orgId,
        orgApiPath(orgId, `prescriptions/${roundId}/documents/word`),
        `предписание-${roundId}.docx`,
      ),
    onSuccess: () => toast.success('Предписание Word скачано'),
    onError: (err: Error) => toast.error(err.message),
  })

  const excel = useMutation({
    mutationFn: () =>
      requestAndDownloadDocument(
        orgId,
        orgApiPath(orgId, `prescriptions/${roundId}/documents/excel`),
        `реестр-${roundId}.xlsx`,
      ),
    onSuccess: () => toast.success('Реестр Excel скачан'),
    onError: (err: Error) => toast.error(err.message),
  })

  return { roundQuery, violationsQuery, addViolation, remediate, closeRound, word, excel }
}
