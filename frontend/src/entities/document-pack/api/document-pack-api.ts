import type {
  DocumentPackDeliverable,
  DocumentPackRun,
  GeneratePackResult,
  QuestionnaireUploadResult,
} from '@/entities/document-pack/model/types'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/api/org-path'
import type { ModuleItemBody } from '@/shared/model/module-item'

function isRecord(value: unknown): value is Record<string, unknown> {
  return Boolean(value) && typeof value === 'object' && !Array.isArray(value)
}

function asList(value: unknown): unknown[] {
  return Array.isArray(value) ? value : []
}

function asString(value: unknown, fallback = ''): string {
  return typeof value === 'string' ? value : fallback
}

function readRun(raw: unknown): DocumentPackRun | null {
  if (!isRecord(raw) || typeof raw.id !== 'string' || !raw.id) return null
  return {
    id: raw.id,
    title: asString(raw.title, 'Без названия'),
    status: asString(raw.status),
    payload: isRecord(raw.payload) ? raw.payload : {},
  }
}

function readDeliverable(raw: unknown, index: number): DocumentPackDeliverable | null {
  if (!isRecord(raw)) return null
  const title = asString(raw.title).trim()
  const code = asString(raw.code).trim() || `section-${index}`
  if (!title && !asString(raw.code).trim()) return null
  return {
    code,
    title: title || 'Раздел без названия',
    template_code: asString(raw.template_code) || null,
  }
}

export function fetchDocumentPackRuns(orgId: string): Promise<DocumentPackRun[]> {
  return apiRequest<unknown>(orgApiPath(orgId, 'document_pack')).then((raw) =>
    asList(raw).flatMap((item) => {
      const row = readRun(item)
      return row ? [row] : []
    }),
  )
}

export function fetchDocumentPackRun(orgId: string, runId: string): Promise<DocumentPackRun> {
  return apiRequest<unknown>(orgApiPath(orgId, `document_pack/${runId}`)).then((raw) => {
    const row = readRun(raw)
    if (!row) throw new Error('Сервер вернул сборку без идентификатора.')
    return row
  })
}

export function createDocumentPackRun(
  orgId: string,
  body: ModuleItemBody,
): Promise<DocumentPackRun> {
  return apiRequest<unknown>(orgApiPath(orgId, 'document_pack'), {
    method: 'POST',
    body,
  }).then((raw) => {
    const row = readRun(raw)
    if (!row) throw new Error('Сервер не вернул созданную сборку.')
    return row
  })
}

export function fetchDeliverables(orgId: string): Promise<DocumentPackDeliverable[]> {
  const query = new URLSearchParams({ _org_id: orgId })
  return apiRequest<unknown>(
    `${orgApiPath(orgId, 'document_pack/deliverables')}?${query.toString()}`,
  ).then((raw) =>
    asList(raw).flatMap((item, index) => {
      const row = readDeliverable(item, index)
      return row ? [row] : []
    }),
  )
}

export function uploadQuestionnaire(
  orgId: string,
  sheets: Record<string, Record<string, unknown>>,
): Promise<QuestionnaireUploadResult> {
  return apiRequest<QuestionnaireUploadResult>(orgApiPath(orgId, 'document_pack/questionnaire'), {
    method: 'POST',
    body: { sheets },
  })
}

export function generateDocumentPack(
  orgId: string,
  body: {
    run_id?: string
    questionnaire?: Record<string, Record<string, unknown>>
    include_readme_docx?: boolean
  },
): Promise<GeneratePackResult> {
  return apiRequest<GeneratePackResult>(orgApiPath(orgId, 'document_pack/generate'), {
    method: 'POST',
    body,
  })
}