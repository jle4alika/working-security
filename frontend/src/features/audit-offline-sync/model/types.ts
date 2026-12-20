export type AuditDraftQueueStatus = 'queued' | 'syncing' | 'synced' | 'skipped' | 'error'

export type AuditDraftItem = {
  client_id: string
  checklist_item_id?: string
  checklist_text?: string
  answer: string
  legal_basis?: string
  penalties?: Record<string, number>
  photo_file_ids?: string[]
  updated_at: string
}

export type AuditOfflineDraft = {
  id: string
  orgId: string
  client_id: string
  server_id?: string
  title: string
  status: string
  updated_at: string
  item_results: AuditDraftItem[]
  queue_status: AuditDraftQueueStatus
  skip_reason?: string
  last_error?: string
  last_action?: 'created' | 'updated'
}

export type AuditServerMapRow = {
  id: string
  orgId: string
  server_id: string
  client_id: string
}

export type AuditSyncUiResult = {
  synced_count: number
  skipped: Array<{ client_id: string; server_id: string; reason: string }>
}
