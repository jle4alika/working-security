import type { ModuleItem, ModuleItemCreate } from '@/shared/model/module-item'
import { apiRequest } from '@/shared/api/client'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { orgApiPath } from '@/shared/api/org-path'

export type AiDraftResult = {
  draft: string
  provider: string
  is_stub: boolean
  requires_approval: boolean
}

export type CoursePublicLink = {
  token: string
  messages_path: string
  expires_at: string
}

export type CourseChatMessage = {
  role: string
  text: string
}

export type AgentStep = {
  code: string
  label: string
  status: string
  detail?: string
}

export type ChatCitation = {
  source: string
  title: string
  url: string
  snippet: string
}

export type PublicCourseMessageResult = {
  step_index: number
  finished: boolean
  message: Record<string, unknown> | string
  buttons: unknown[]
  messages: CourseChatMessage[]
  reply: string
  provider: string | null
  is_stub: boolean | null
  agent_status?: string | null
  steps?: AgentStep[]
  citations?: ChatCitation[]
}

export type CabinetCourseMessageResult = {
  messages: CourseChatMessage[]
  reply: string
  provider: string | null
  is_stub: boolean | null
  agent_status?: string | null
  steps?: AgentStep[]
  citations?: ChatCitation[]
}

export async function fetchChatbotCourses(orgId: string): Promise<ModuleItem[]> {
  return apiRequest<ModuleItem[]>(`/orgs/${orgId}/chatbot_courses`)
}

export async function createChatbotCourse(
  orgId: string,
  body: ModuleItemCreate,
): Promise<ModuleItem> {
  return apiRequest<ModuleItem>(`/orgs/${orgId}/chatbot_courses`, { method: 'POST', body })
}

export async function requestAiDraft(
  orgId: string,
  courseId: string,
  prompt: string,
): Promise<AiDraftResult> {
  return apiRequest<AiDraftResult>(`/orgs/${orgId}/chatbot_courses/${courseId}/ai-draft`, {
    method: 'POST',
    body: { prompt },
  })
}

export async function publishChatbotCourse(
  orgId: string,
  courseId: string,
  steps: Record<string, unknown>[],
): Promise<{ id: string; status: string; steps_count: number }> {
  return apiRequest(`/orgs/${orgId}/chatbot_courses/${courseId}/publish`, {
    method: 'POST',
    body: { steps },
  })
}

export async function createCoursePublicLink(
  orgId: string,
  courseId: string,
): Promise<CoursePublicLink> {
  return apiRequest<CoursePublicLink>(`/orgs/${orgId}/chatbot_courses/${courseId}/public-link`, {
    method: 'POST',
  })
}

export function downloadChatbotCourseWord(orgId: string, courseId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `chatbot_courses/${courseId}/documents/word`),
    { method: 'POST' },
    `course-${courseId}.docx`,
  ).then(() => undefined)
}

export function downloadChatbotCourseExcel(orgId: string, courseId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `chatbot_courses/${courseId}/documents/excel`),
    { method: 'POST' },
    `course-${courseId}.xlsx`,
  ).then(() => undefined)
}

export async function sendPublicCourseMessage(
  token: string,
  body: { learner_name?: string; action?: string; answer_key?: string | null; text?: string },
): Promise<PublicCourseMessageResult> {
  return apiRequest<PublicCourseMessageResult>(`/public/courses/${token}/messages`, {
    method: 'POST',
    body,
    skipAuth: true,
  })
}

export async function sendCabinetCourseMessage(
  orgId: string,
  courseId: string,
  body: { action?: string; text?: string },
): Promise<CabinetCourseMessageResult> {
  return apiRequest<CabinetCourseMessageResult>(
    `/orgs/${orgId}/chatbot_courses/${courseId}/messages`,
    {
      method: 'POST',
      body: { action: body.action ?? 'chat', text: body.text ?? '' },
    },
  )
}