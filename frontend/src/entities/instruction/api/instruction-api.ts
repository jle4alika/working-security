import type { InstructionProject } from '@/entities/instruction/model/types'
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

function asNullableString(value: unknown): string | null {
  return typeof value === 'string' && value.length > 0 ? value : null
}

function readInstruction(raw: unknown): InstructionProject | null {
  if (!isRecord(raw) || typeof raw.id !== 'string' || !raw.id) return null
  const status = asString(raw.status)
  return {
    id: raw.id,
    title: asString(raw.title, 'Без названия'),
    status,
    workflow_status: asString(raw.workflow_status, status),
    published_at: asNullableString(raw.published_at),
    review_due_date: asNullableString(raw.review_due_date),
    payload: isRecord(raw.payload) ? raw.payload : {},
  }
}

function readInstructionList(raw: unknown): InstructionProject[] {
  return asList(raw).flatMap((item) => {
    const row = readInstruction(item)
    return row ? [row] : []
  })
}

export function fetchInstructions(orgId: string): Promise<InstructionProject[]> {
  return apiRequest<unknown>(orgApiPath(orgId, 'instructions')).then(readInstructionList)
}

export function fetchInstruction(orgId: string, projectId: string): Promise<InstructionProject> {
  return apiRequest<unknown>(orgApiPath(orgId, `instructions/${projectId}`)).then((raw) => {
    const row = readInstruction(raw)
    if (!row) throw new Error('Сервер вернул инструкцию без идентификатора.')
    return row
  })
}

export function createInstruction(
  orgId: string,
  body: ModuleItemBody,
): Promise<InstructionProject> {
  return apiRequest<unknown>(orgApiPath(orgId, 'instructions'), {
    method: 'POST',
    body,
  }).then((raw) => {
    const row = readInstruction(raw)
    if (!row) throw new Error('Сервер не вернул созданную инструкцию.')
    return row
  })
}

export function patchInstruction(
  orgId: string,
  projectId: string,
  body: Partial<{
    title: string
    review_due_date: string
    payload: Record<string, unknown>
    workflow_status: string
  }>,
): Promise<InstructionProject> {
  return apiRequest<unknown>(orgApiPath(orgId, `instructions/${projectId}`), {
    method: 'PATCH',
    body,
  }).then((raw) => {
    const row = readInstruction(raw)
    if (!row) throw new Error('Сервер не вернул обновлённую инструкцию.')
    return row
  })
}

export function publishInstruction(orgId: string, projectId: string): Promise<InstructionProject> {
  return apiRequest<unknown>(orgApiPath(orgId, `instructions/${projectId}/publish`), {
    method: 'POST',
  }).then((raw) => {
    const row = readInstruction(raw)
    if (!row) throw new Error('Сервер не подтвердил публикацию инструкции.')
    return row
  })
}
