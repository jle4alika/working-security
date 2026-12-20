import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect } from 'react'
import { toast } from 'sonner'

import { fetchInstruction, patchInstruction, publishInstruction } from '@/entities/instruction'
import { requestAndDownloadDocument } from '@/shared/api/document-export-api'
import { orgApiPath } from '@/shared/api/org-path'

type UseInstructionDetailArgs = {
  orgId: string
  projectId: string | undefined
  reviewDate: string
  setReviewDate: (value: string) => void
}

export function useInstructionDetail({
  orgId,
  projectId,
  reviewDate,
  setReviewDate,
}: UseInstructionDetailArgs) {
  const queryClient = useQueryClient()
  const detailKey = ['instructions', 'detail', orgId, projectId] as const

  const detailQuery = useQuery({
    queryKey: detailKey,
    queryFn: () => fetchInstruction(orgId, projectId!),
    enabled: Boolean(orgId && projectId),
  })

  useEffect(() => {
    if (!detailQuery.isSuccess) return
    const value = detailQuery.data?.review_due_date
    if (typeof value === 'string' && value.length >= 10) {
      setReviewDate(value.slice(0, 10))
      return
    }
    setReviewDate('')
  }, [detailQuery.data?.id, detailQuery.data?.review_due_date, detailQuery.isSuccess, setReviewDate])

  const saveReview = useMutation({
    mutationFn: () =>
      patchInstruction(orgId, projectId!, {
        review_due_date: reviewDate || undefined,
      }),
    onSuccess: () => {
      toast.success('Дата пересмотра сохранена')
      void queryClient.invalidateQueries({ queryKey: detailKey })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const publish = useMutation({
    mutationFn: () => publishInstruction(orgId, projectId!),
    onSuccess: () => {
      toast.success('Инструкция опубликована')
      void queryClient.invalidateQueries({ queryKey: detailKey })
      void queryClient.invalidateQueries({ queryKey: ['instructions', 'list', orgId] })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const word = useMutation({
    mutationFn: () =>
      requestAndDownloadDocument(
        orgId,
        orgApiPath(orgId, `instructions/${projectId}/documents/word`),
        `инструкция-${projectId}.docx`,
      ),
    onSuccess: () => toast.success('Документ скачан'),
    onError: (err: Error) => toast.error(err.message),
  })

  const excel = useMutation({
    mutationFn: () =>
      requestAndDownloadDocument(
        orgId,
        orgApiPath(orgId, `instructions/${projectId}/documents/excel`),
        `инструкция-${projectId}.xlsx`,
      ),
    onSuccess: () => toast.success('Таблица скачана'),
    onError: (err: Error) => toast.error(err.message),
  })

  return { detailQuery, saveReview, publish, word, excel }
}
