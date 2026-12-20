import { useMutation, useQuery, useQueryClient, type UseQueryOptions } from '@tanstack/react-query'

import {
  DEMO_EXAM_BANK_CODE,
  createExam,
  createExamPublicLink,
  downloadExamSessionExcel,
  downloadExamSessionWord,
  fetchExams,
} from '@/entities/exams'
import { ROUTES } from '@/shared/config/routes'
import { ApiError } from '@/shared/api/client'
import { readableError } from '@/shared/lib/ru-labels'
import { toast } from 'sonner'

type UseExamsArgs = {
  orgId: string
  onCreated: () => void
  onPublicUrl: (url: string) => void
}

function examsQueryKey(orgId: string) {
  return ['exams', orgId] as const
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

export function useExams({ orgId, onCreated, onPublicUrl }: UseExamsArgs) {
  const queryClient = useQueryClient()

  const examsQuery = useModuleScopedQuery({
    queryKey: examsQueryKey(orgId),
    queryFn: () => fetchExams(orgId),
  })

  const create = useMutation({
    mutationFn: (examTitle: string) =>
      createExam(orgId, {
        title: examTitle,
        status: 'active',
        payload: { bank_code: DEMO_EXAM_BANK_CODE },
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: examsQueryKey(orgId) })
      onCreated()
    },
  })

  const publicLink = useMutation({
    mutationFn: (sessionId: string) => createExamPublicLink(orgId, sessionId),
    onSuccess: (data) => {
      onPublicUrl(`${window.location.origin}${ROUTES.publicExam(data.token)}`)
    },
  })

  const wordMutation = useMutation({
    mutationFn: (sessionId: string) => downloadExamSessionWord(orgId, sessionId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (sessionId: string) => downloadExamSessionExcel(orgId, sessionId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  return { examsQuery, create, publicLink, wordMutation, excelMutation }
}
