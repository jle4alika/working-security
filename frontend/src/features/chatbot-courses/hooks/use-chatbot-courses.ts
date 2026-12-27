import { useMutation, useQuery, useQueryClient, type UseQueryOptions } from '@tanstack/react-query'

import {
  createChatbotCourse,
  createCoursePublicLink,
  downloadChatbotCourseExcel,
  downloadChatbotCourseWord,
  fetchChatbotCourses,
  publishChatbotCourse,
  requestAiDraft,
  sendCabinetCourseMessage,
} from '@/entities/chatbot-courses'
import { ROUTES } from '@/shared/config/routes'
import { ApiError } from '@/shared/api/client'
import { readableError } from '@/shared/lib/ru-labels'
import { toast } from 'sonner'

type UseChatbotCoursesArgs = {
  orgId: string
  selectedId: string | null
  prompt: string
  draftText: string | null
  onCreated: (course: { id: string }) => void
  onDraft: (draft: { text: string; isStub: boolean }) => void
  onPublicUrl: (url: string) => void
}

function coursesQueryKey(orgId: string) {
  return ['chatbot_courses', orgId] as const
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

export function useChatbotCourses({
  orgId,
  selectedId,
  prompt,
  draftText,
  onCreated,
  onDraft,
  onPublicUrl,
}: UseChatbotCoursesArgs) {
  const queryClient = useQueryClient()

  const coursesQuery = useModuleScopedQuery({
    queryKey: coursesQueryKey(orgId),
    queryFn: () => fetchChatbotCourses(orgId),
  })

  const create = useMutation({
    mutationFn: (courseTitle: string) =>
      createChatbotCourse(orgId, { title: courseTitle, status: 'draft', payload: { steps: [] } }),
    onSuccess: (course) => {
      void queryClient.invalidateQueries({ queryKey: coursesQueryKey(orgId) })
      onCreated(course)
    },
  })

  const aiDraft = useMutation({
    mutationFn: () => requestAiDraft(orgId, selectedId!, prompt.trim()),
    onSuccess: (data) => {
      onDraft({ text: data.draft, isStub: data.is_stub })
    },
  })

  const publish = useMutation({
    mutationFn: () => {
      const text = draftText?.trim()
      if (!text) {
        throw new Error('Сначала получите черновик урока. Публиковать нечего: сервер не примет курс без шагов.')
      }
      return publishChatbotCourse(orgId, selectedId!, [{ text }])
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: coursesQueryKey(orgId) })
    },
  })

  const publicLink = useMutation({
    mutationFn: () => createCoursePublicLink(orgId, selectedId!),
    onSuccess: (data) => {
      onPublicUrl(`${window.location.origin}${ROUTES.publicCourse(data.token)}`)
    },
  })

  const wordMutation = useMutation({
    mutationFn: (courseId: string) => downloadChatbotCourseWord(orgId, courseId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (courseId: string) => downloadChatbotCourseExcel(orgId, courseId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  const previewChat = useMutation({
    mutationFn: (text: string) => sendCabinetCourseMessage(orgId, selectedId!, { action: 'chat', text }),
  })

  return {
    coursesQuery,
    create,
    aiDraft,
    publish,
    publicLink,
    wordMutation,
    excelMutation,
    previewChat,
  }
}
