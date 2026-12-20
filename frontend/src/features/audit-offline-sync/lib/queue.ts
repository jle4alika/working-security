import type { AuditSyncItem } from '@/entities/audit'
import { IDB_STORES, idbDelete, idbGet, idbGetAll, idbPut } from '@/shared/lib/idb'

import type {
  AuditDraftItem,
  AuditOfflineDraft,
  AuditServerMapRow,
} from '@/features/audit-offline-sync/model/types'

export function draftRecordId(orgId: string, clientId: string): string {
  return `${orgId}:${clientId}`
}

export function serverMapId(orgId: string, serverId: string): string {
  return `${orgId}:${serverId}`
}

export function nowIso(): string {
  return new Date().toISOString()
}

export function newClientId(): string {
  return crypto.randomUUID()
}

export async function listDrafts(orgId: string): Promise<AuditOfflineDraft[]> {
  const rows = await idbGetAll<AuditOfflineDraft>(IDB_STORES.auditDrafts)
  return rows
    .filter((row) => row.orgId === orgId)
    .sort((a, b) => b.updated_at.localeCompare(a.updated_at))
}

export async function getDraft(orgId: string, clientId: string): Promise<AuditOfflineDraft | undefined> {
  return idbGet<AuditOfflineDraft>(IDB_STORES.auditDrafts, draftRecordId(orgId, clientId))
}

export async function putDraft(draft: AuditOfflineDraft): Promise<void> {
  await idbPut(IDB_STORES.auditDrafts, draft)
}

export async function deleteDraft(orgId: string, clientId: string): Promise<void> {
  await idbDelete(IDB_STORES.auditDrafts, draftRecordId(orgId, clientId))
}

export async function rememberServerClientId(
  orgId: string,
  serverId: string,
  clientId: string,
): Promise<void> {
  const row: AuditServerMapRow = {
    id: serverMapId(orgId, serverId),
    orgId,
    server_id: serverId,
    client_id: clientId,
  }
  await idbPut(IDB_STORES.auditServerMap, row)
}

export async function clientIdForServer(orgId: string, serverId: string): Promise<string | undefined> {
  const row = await idbGet<AuditServerMapRow>(IDB_STORES.auditServerMap, serverMapId(orgId, serverId))
  return row?.client_id
}

export function draftsPendingSync(drafts: AuditOfflineDraft[]): AuditOfflineDraft[] {
  return drafts.filter((draft) => draft.queue_status !== 'synced')
}

export function toSyncItems(drafts: AuditOfflineDraft[]): AuditSyncItem[] {
  return draftsPendingSync(drafts).map((draft) => ({
    client_id: draft.client_id,
    title: draft.title,
    status: draft.status,
    updated_at: draft.updated_at,
    item_results: draft.item_results.map((item) => ({
      client_id: item.client_id,
      checklist_item_id: item.checklist_item_id,
      answer: item.answer,
      legal_basis: item.legal_basis,
      penalties: item.penalties,
      photo_file_ids: item.photo_file_ids,
      updated_at: item.updated_at,
    })),
  }))
}

export function upsertDraftItem(
  items: AuditDraftItem[],
  next: AuditDraftItem,
): AuditDraftItem[] {
  const index = items.findIndex((item) => item.client_id === next.client_id)
  if (index < 0) return [...items, next]
  return items.map((item, i) => (i === index ? next : item))
}
