import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { toast } from 'sonner'

import { fetchInstruction, patchInstruction, publishInstruction } from '@/entities/instruction'
import {
  emptyInstructionContent,
  instructionContentFromPayload,
  instructionContentToPayload,
  type InstructionContentFields,
} from '@/features/instruction/lib/instruction-fields'
import { requestAndDownloadDocument } from '@/shared/api/document-export-api'
import { orgApiPath } from '@/shared/api/org-path'
import { readableError } from '@/shared/lib/ru-labels'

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
  const [content, setContent] = useState<InstructionContentFields>(emptyInstructionContent)

  const detailQuery = useQuery({
    queryKey: detailKey,
    queryFn: () => fetchInstruction(orgId, projectId!),
    enabled: Boolean(orgId && projectId),
  })

  useEffect(() => {
    if (!detailQuery.isSuccess || !detailQuery.data) return
    const value = detailQuery.data.review_due_date
    if (typeof value === 'string' && value.length >= 10) {
      setReviewDate(value.slice(0, 10))
    } else {
      setReviewDate('')
    }
    setContent(instructionContentFromPayload(detailQuery.data.payload))
  }, [detailQuery.data?.id, detailQuery.data?.payload, detailQuery.data?.review_due_date, detailQuery.isSuccess, setReviewDate])

  const patchField = (key: keyof InstructionContentFields, value: string) => {
    setContent((current) => ({ ...current, [key]: value }))
  }

  const saveContent = useMutation({
    mutationFn: () => {
      const title = content.profession.trim() || detailQuery.data?.title || 'Инструкция'
      return patchInstruction(orgId, projectId!, {
        title,
        payload: instructionContentToPayload(content),
      })
    },
    onSuccess: () => {
      toast.success('Текст инструкции сохранён')
      void queryClient.invalidateQueries({ queryKey: detailKey })
      void queryClient.invalidateQueries({ queryKey: ['instructions', 'list', orgId] })
    },
    onError: (err: unknown) =>
      toast.error(readableError(err, 'Не удалось сохранить текст инструкции.')),
  })

  const saveReview = useMutation({
    mutationFn: () =>
      patchInstruction(orgId, projectId!, {
        review_due_date: reviewDate || undefined,
      }),
    onSuccess: () => {
      toast.success('Дата пересмотра сохранена')
      void queryClient.invalidateQueries({ queryKey: detailKey })
    },
    onError: (err: unknown) =>
      toast.error(readableError(err, 'Не удалось сохранить дату пересмотра.')),
  })

  const publish = useMutation({
    mutationFn: () => publishInstruction(orgId, projectId!),
    onSuccess: () => {
      toast.success('Инструкция опубликована')
      void queryClient.invalidateQueries({ queryKey: detailKey })
      void queryClient.invalidateQueries({ queryKey: ['instructions', 'list', orgId] })
    },
    onError: (err: unknown) =>
      toast.error(readableError(err, 'Не удалось опубликовать инструкцию.')),
  })

  const word = useMutation({
    mutationFn: () =>
      requestAndDownloadDocument(
        orgId,
        orgApiPath(orgId, `instructions/${projectId}/documents/word`),
        `инструкция-${projectId}.docx`,
      ),
    onSuccess: () => toast.success('Документ скачан'),
    onError: (err: unknown) => toast.error(readableError(err, 'Не удалось сформировать документ.')),
  })

  const excel = useMutation({
    mutationFn: () =>
      requestAndDownloadDocument(
        orgId,
        orgApiPath(orgId, `instructions/${projectId}/documents/excel`),
        `инструкция-${projectId}.xlsx`,
      ),
    onSuccess: () => toast.success('Таблица скачана'),
    onError: (err: unknown) => toast.error(readableError(err, 'Не удалось сформировать таблицу.')),
  })

  return { detailQuery, content, patchField, saveContent, saveReview, publish, word, excel }
}