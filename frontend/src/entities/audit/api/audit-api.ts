import type {
  AuditChecklistItem,
  AuditItemResult,
  AuditListItem,
  AuditShareResponse,
  AuditSyncItem,
  AuditSyncResponse,
  AuditSyncSkipped,
  AuditSyncSynced,
  PublicAuditReport,
  RemediationPlan,
} from '@/entities/audit/model/types'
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

function asPenalties(value: unknown): Record<string, number> {
  if (!isRecord(value)) return {}
  const penalties: Record<string, number> = {}
  for (const [key, amount] of Object.entries(value)) {
    if (typeof amount === 'number' && Number.isFinite(amount)) {
      penalties[key] = amount
    }
  }
  return penalties
}

function readAudit(raw: unknown): AuditListItem | null {
  if (!isRecord(raw) || typeof raw.id !== 'string' || !raw.id) return null
  return {
    id: raw.id,
    title: asString(raw.title, 'Без названия'),
    status: asString(raw.status),
    payload: isRecord(raw.payload) ? raw.payload : {},
  }
}

function readChecklistItem(raw: unknown): AuditChecklistItem | null {
  if (!isRecord(raw) || typeof raw.id !== 'string' || !raw.id) return null
  return {
    id: raw.id,
    text: asString(raw.text),
    industry_block: asNullableString(raw.industry_block),
    penalties: asPenalties(raw.penalties),
    edition_id: asNullableString(raw.edition_id),
  }
}

function readItemResult(raw: unknown): AuditItemResult | null {
  if (!isRecord(raw) || typeof raw.id !== 'string' || !raw.id) return null
  return {
    id: raw.id,
    checklist_item_id: asNullableString(raw.checklist_item_id),
    checklist_text: asNullableString(raw.checklist_text),
    answer: asString(raw.answer),
    legal_basis: asString(raw.legal_basis),
    penalties: asPenalties(raw.penalties),
    photo_file_ids: asList(raw.photo_file_ids).filter(
      (id): id is string => typeof id === 'string' && id.length > 0,
    ),
    updated_at: asNullableString(raw.updated_at),
  }
}

function readPlan(raw: unknown): RemediationPlan {
  if (!isRecord(raw)) return { status: 'draft', payload: {} }
  return {
    status: asString(raw.status, 'draft') || 'draft',
    payload: isRecord(raw.payload) ? raw.payload : {},
  }
}

export function fetchAudits(orgId: string): Promise<AuditListItem[]> {
  return apiRequest<unknown>(orgApiPath(orgId, 'audit')).then((raw) =>
    asList(raw).flatMap((item) => {
      const row = readAudit(item)
      return row ? [row] : []
    }),
  )
}

export function fetchAudit(orgId: string, auditId: string): Promise<AuditListItem> {
  return apiRequest<unknown>(orgApiPath(orgId, `audit/${auditId}`)).then((raw) => {
    const row = readAudit(raw)
    if (!row) throw new Error('Сервер вернул проверку без идентификатора.')
    return row
  })
}

export function createAudit(orgId: string, body: ModuleItemBody): Promise<AuditListItem> {
  return apiRequest<unknown>(orgApiPath(orgId, 'audit'), { method: 'POST', body }).then((raw) => {
    const row = readAudit(raw)
    if (!row) throw new Error('Сервер не вернул созданную проверку.')
    return row
  })
}

export function fetchAuditChecklist(orgId: string): Promise<AuditChecklistItem[]> {
  return apiRequest<unknown>(orgApiPath(orgId, 'audits/checklist')).then((raw) =>
    asList(raw).flatMap((item) => {
      const row = readChecklistItem(item)
      return row ? [row] : []
    }),
  )
}

export function fetchAuditItems(orgId: string, auditId: string): Promise<AuditItemResult[]> {
  return apiRequest<unknown>(orgApiPath(orgId, `audits/${auditId}/items`)).then((raw) =>
    asList(raw).flatMap((item) => {
      const row = readItemResult(item)
      return row ? [row] : []
    }),
  )
}

export function createAuditItem(
  orgId: string,
  auditId: string,
  body: {
    checklist_item_id?: string
    answer?: string
    legal_basis?: string
    penalties?: Record<string, number>
  },
): Promise<AuditItemResult> {
  return apiRequest<unknown>(orgApiPath(orgId, `audits/${auditId}/items`), {
    method: 'POST',
    body,
  }).then((raw) => {
    const row = readItemResult(raw)
    if (!row) throw new Error('Сервер не вернул добавленный пункт.')
    return row
  })
}

export function patchAuditItem(
  orgId: string,
  auditId: string,
  itemId: string,
  body: Partial<{
    answer: string
    legal_basis: string
    penalties: Record<string, number>
  }>,
): Promise<AuditItemResult> {
  return apiRequest<unknown>(orgApiPath(orgId, `audits/${auditId}/items/${itemId}`), {
    method: 'PATCH',
    body,
  }).then((raw) => {
    const row = readItemResult(raw)
    if (!row) throw new Error('Сервер не вернул изменённый пункт.')
    return row
  })
}

export function fetchRemediationPlan(orgId: string, auditId: string): Promise<RemediationPlan> {
  return apiRequest<unknown>(orgApiPath(orgId, `audits/${auditId}/remediation-plan`)).then(readPlan)
}

export function saveRemediationPlan(
  orgId: string,
  auditId: string,
  body: RemediationPlan,
): Promise<RemediationPlan> {
  return apiRequest<unknown>(orgApiPath(orgId, `audits/${auditId}/remediation-plan`), {
    method: 'PUT',
    body,
  }).then(readPlan)
}

export function uploadAuditPhoto(
  orgId: string,
  auditId: string,
  file: File,
  itemResultId?: string,
): Promise<void> {
  const body = new FormData()
  body.append('file', file)
  if (itemResultId) body.append('item_result_id', itemResultId)
  return apiRequest<unknown>(orgApiPath(orgId, `audits/${auditId}/photos`), {
    method: 'POST',
    body,
  }).then(() => undefined)
}

function readSyncSynced(raw: unknown): AuditSyncSynced | null {
  if (!isRecord(raw) || typeof raw.server_id !== 'string' || !raw.server_id) return null
  const action = raw.action === 'updated' ? 'updated' : 'created'
  return {
    client_id: typeof raw.client_id === 'string' ? raw.client_id : null,
    server_id: raw.server_id,
    action,
  }
}

function readSyncSkipped(raw: unknown): AuditSyncSkipped | null {
  if (!isRecord(raw) || typeof raw.client_id !== 'string' || !raw.client_id) return null
  return {
    client_id: raw.client_id,
    server_id: asString(raw.server_id),
    reason: asString(raw.reason, 'conflict_server_kept'),
  }
}

export function syncAudits(orgId: string, items: AuditSyncItem[]): Promise<AuditSyncResponse> {
  return apiRequest<unknown>(orgApiPath(orgId, 'audits/sync'), {
    method: 'POST',
    body: { items },
  }).then((raw) => {
    if (!isRecord(raw)) {
      return { synced: [], skipped: [], synced_count: 0 }
    }
    const synced = asList(raw.synced).flatMap((item) => {
      const row = readSyncSynced(item)
      return row ? [row] : []
    })
    const skipped = asList(raw.skipped).flatMap((item) => {
      const row = readSyncSkipped(item)
      return row ? [row] : []
    })
    const syncedCount =
      typeof raw.synced_count === 'number' && Number.isFinite(raw.synced_count)
        ? raw.synced_count
        : synced.length
    return { synced, skipped, synced_count: syncedCount }
  })
}

export function shareAudit(orgId: string, auditId: string): Promise<AuditShareResponse> {
  return apiRequest<AuditShareResponse>(orgApiPath(orgId, `audits/${auditId}/share`), {
    method: 'POST',
  })
}

function readPublicReport(raw: unknown): PublicAuditReport {
  if (!isRecord(raw) || !isRecord(raw.audit)) {
    throw new Error('Сервер вернул отчёт без сводки.')
  }
  const audit = raw.audit
  return {
    resource_type: asString(raw.resource_type, 'audit'),
    expires_at: asNullableString(raw.expires_at),
    audit: {
      title: asString(audit.title, 'Проверка'),
      status: asString(audit.status),
      inspection_date: asNullableString(audit.inspection_date),
      penalties: asPenalties(audit.penalties),
      remediation_status: asNullableString(audit.remediation_status),
      items: asList(audit.items).flatMap((item) => {
        if (!isRecord(item)) return []
        return [
          {
            text: asString(item.text, 'Пункт без формулировки'),
            answer: asString(item.answer),
            legal_basis: asNullableString(item.legal_basis) ?? undefined,
            penalties: asPenalties(item.penalties),
          },
        ]
      }),
    },
  }
}

export function fetchPublicAuditReport(token: string): Promise<PublicAuditReport> {
  return apiRequest<unknown>(`/public/audit-reports/${token}`, { skipAuth: true }).then(readPublicReport)
}
