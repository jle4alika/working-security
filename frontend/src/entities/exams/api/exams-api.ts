import type { ModuleItem, ModuleItemCreate } from '@/shared/model/module-item'
import { apiRequest } from '@/shared/api/client'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { orgApiPath } from '@/shared/api/org-path'

export type ExamPublicLink = {
  token: string
  public_path: string
  expires_at: string
  session_title: string
}

export type ExamQuestionOption = {
  id: string
  text: string
}

export type PublicExamQuestion = {
  id: string
  text: string
  options: ExamQuestionOption[]
}

export type PublicExamStartResult = {
  attempt_id: string
  session_title: string
  bank_title?: string
  bank_code?: string
  questions: PublicExamQuestion[]
  passing_percent: number
  status: string
}

export type PublicExamFinishResult = {
  attempt_id: string
  session_title: string
  status: string
  score: number
  total: number
  percent: number
  passing_percent: number
  passed: boolean
  finished_at: string
}

export const DEMO_EXAM_BANK_CODE = 'demo_ot'

export async function fetchExams(orgId: string): Promise<ModuleItem[]> {
  return apiRequest<ModuleItem[]>(`/orgs/${orgId}/exams`)
}

export async function createExam(orgId: string, body: ModuleItemCreate): Promise<ModuleItem> {
  return apiRequest<ModuleItem>(`/orgs/${orgId}/exams`, { method: 'POST', body })
}

export async function createExamPublicLink(
  orgId: string,
  sessionId: string,
): Promise<ExamPublicLink> {
  return apiRequest<ExamPublicLink>(`/orgs/${orgId}/exams/${sessionId}/public-link`, {
    method: 'POST',
  })
}

export function downloadExamSessionWord(orgId: string, sessionId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `exams/${sessionId}/documents/word`),
    { method: 'POST' },
    `exam-${sessionId}.docx`,
  ).then(() => undefined)
}

export function downloadExamSessionExcel(orgId: string, sessionId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `exams/${sessionId}/documents/excel`),
    { method: 'POST' },
    `exam-${sessionId}.xlsx`,
  ).then(() => undefined)
}

export async function startPublicExam(
  token: string,
  body: { learner_name: string; employee_id?: string | null },
): Promise<PublicExamStartResult> {
  return apiRequest<PublicExamStartResult>(`/public/exams/${token}/start`, {
    method: 'POST',
    body,
    skipAuth: true,
  })
}

export async function finishPublicExam(
  token: string,
  attemptId: string,
  body: { answers: { question_id: string; option_id: string }[] },
): Promise<PublicExamFinishResult> {
  return apiRequest<PublicExamFinishResult>(`/public/exams/${token}/attempts/${attemptId}/finish`, {
    method: 'POST',
    body,
    skipAuth: true,
  })
}