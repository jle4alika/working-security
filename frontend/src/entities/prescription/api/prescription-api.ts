import type { PrescriptionRound, PrescriptionViolation } from '@/entities/prescription/model/types'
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

function readRound(raw: unknown): PrescriptionRound | null {
  if (!isRecord(raw) || typeof raw.id !== 'string' || !raw.id) return null
  const status = asString(raw.status)
  return {
    id: raw.id,
    title: asString(raw.title, 'Без названия'),
    status,
    stage: asString(raw.stage),
    audit_inspection_id: asNullableString(raw.audit_inspection_id),
    workflow_status: asString(raw.workflow_status, status),
    has_overdue_violations: raw.has_overdue_violations === true,
    payload: isRecord(raw.payload) ? raw.payload : {},
  }
}

function readViolation(raw: unknown): PrescriptionViolation | null {
  if (!isRecord(raw) || typeof raw.id !== 'string' || !raw.id) return null
  return {
    id: raw.id,
    department_name: asString(raw.department_name),
    measure: asString(raw.measure),
    due_date: asNullableString(raw.due_date),
    remediated_at: asNullableString(raw.remediated_at),
    overdue: raw.overdue === true,
    checklist_item_id: asNullableString(raw.checklist_item_id),
  }
}

function readRoundList(raw: unknown): PrescriptionRound[] {
  return asList(raw).flatMap((item) => {
    const row = readRound(item)
    return row ? [row] : []
  })
}

export function fetchPrescriptions(orgId: string): Promise<PrescriptionRound[]> {
  return apiRequest<unknown>(orgApiPath(orgId, 'prescriptions')).then(readRoundList)
}

export function fetchPrescription(orgId: string, roundId: string): Promise<PrescriptionRound> {
  return apiRequest<unknown>(orgApiPath(orgId, `prescriptions/${roundId}`)).then((raw) => {
    const row = readRound(raw)
    if (!row) throw new Error('Сервер вернул обход без идентификатора.')
    return row
  })
}

export function createPrescription(orgId: string, body: ModuleItemBody): Promise<PrescriptionRound> {
  return apiRequest<unknown>(orgApiPath(orgId, 'prescriptions'), {
    method: 'POST',
    body,
  }).then((raw) => {
    const row = readRound(raw)
    if (!row) throw new Error('Сервер не вернул созданный обход.')
    return row
  })
}

export function patchPrescription(
  orgId: string,
  roundId: string,
  body: { status?: string; stage?: string; title?: string },
): Promise<PrescriptionRound> {
  return apiRequest<unknown>(orgApiPath(orgId, `prescriptions/${roundId}`), {
    method: 'PATCH',
    body,
  }).then((raw) => {
    const row = readRound(raw)
    if (!row) throw new Error('Сервер не вернул обновлённый обход.')
    return row
  })
}

export function fetchViolations(orgId: string, roundId: string): Promise<PrescriptionViolation[]> {
  return apiRequest<unknown>(orgApiPath(orgId, `prescriptions/${roundId}/violations`)).then((raw) =>
    asList(raw).flatMap((item) => {
      const row = readViolation(item)
      return row ? [row] : []
    }),
  )
}

export function createViolation(
  orgId: string,
  roundId: string,
  body: {
    department_name?: string
    measure?: string
    due_date?: string
    checklist_item_id?: string
  },
): Promise<PrescriptionViolation> {
  return apiRequest<unknown>(orgApiPath(orgId, `prescriptions/${roundId}/violations`), {
    method: 'POST',
    body,
  }).then((raw) => {
    const row = readViolation(raw)
    if (!row) throw new Error('Сервер не вернул созданное нарушение.')
    return row
  })
}

export function patchViolation(
  orgId: string,
  roundId: string,
  violationId: string,
  body: { remediated?: boolean; measure?: string; due_date?: string },
): Promise<PrescriptionViolation> {
  return apiRequest<unknown>(
    orgApiPath(orgId, `prescriptions/${roundId}/violations/${violationId}`),
    { method: 'PATCH', body },
  ).then((raw) => {
    const row = readViolation(raw)
    if (!row) throw new Error('Сервер не вернул обновлённое нарушение.')
    return row
  })
}
